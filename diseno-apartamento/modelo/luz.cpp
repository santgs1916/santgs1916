// Simulador de luz por texel (Embree). Lee escena.bin, escribe irradiancias en float32.
//
// Canales (todos con rebotes de color):
//   cielo   : 3 zonas del cielo visto por ventanas y balcón (alto > 30°, bajo 0-30°, suelo < 0°)  [2048]
//   abierto : cielo parejo sin techo, para la vista de maqueta                                     [2048]
//   lamparas: un canal por grupo                                                                   [1024]
//   sol     : solo la luz rebotada, por dirección del sol (la directa la pinta el visor)           [512]
#include <embree4/rtcore.h>
#include <algorithm>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <omp.h>
using namespace std;

struct V { float x, y, z; };
static inline V operator+(V a, V b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
static inline V operator-(V a, V b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
static inline V operator*(V a, float s) { return {a.x * s, a.y * s, a.z * s}; }
static inline float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline V cruz(V a, V b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
static inline float lar(V a) { return sqrtf(dot(a, a)); }
static inline V nor(V a) { float l = lar(a); return l > 1e-20f ? a * (1 / l) : V{0, 1, 0}; }
static const float PI = 3.14159265358979f;

struct Azar {  // sucesión R2 con corrimiento por texel
  uint64_t s; float a, b;
  static uint64_t mezcla(uint64_t z) { z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ull; z = (z ^ (z >> 27)) * 0x94d049bb133111ebull; return z ^ (z >> 31); }
  Azar(uint64_t k) { s = mezcla(k * 0x9e3779b97f4a7c15ull + 0x1234567); a = f(); b = f(); }
  float f() { s += 0x9e3779b97f4a7c15ull; return (mezcla(s) >> 40) * (1.0f / 16777216.0f); }
  void r2(int i, float& u, float& v) const {
    double x = a + i * 0.7548776662466927, y = b + i * 0.5698402909980532;
    u = (float)(x - floor(x)); v = (float)(y - floor(y));
  }
};
static void base(V n, V& t, V& b) {
  float s = copysignf(1.0f, n.z), a = -1.0f / (s + n.z), c = n.x * n.y * a;
  t = {1 + s * n.x * n.x * a, s * c, -s * n.x}; b = {c, s + n.y * n.y * a, -n.y};
}
static inline V coseno(V n, float u, float v) {
  V t, b; base(n, t, b);
  float r = sqrtf(u), f = 2 * PI * v;
  return nor(t * (r * cosf(f)) + b * (r * sinf(f)) + n * sqrtf(max(0.f, 1 - u)));
}

// ---------------------------------------------------------------- datos
struct Bola { int x, y, lado, cfg, nodo; V c; float r, ry; };
struct Luz { int grupo, tipo, nada; V p, q, u, d; float r, lm, haz; };   // d = hacia dónde alumbra; rect: p esquina, q y u lados
struct Portal { float x, z0, z1, y0, y1; };
struct Rect { float x0, x1, z0, z1; };
int nV, nT, nC, TAM, nB, nL, nG, nP, nS, nN, nR, MANCHAS; float ALTO;
vector<V> Pv, Nv; vector<float> Lm, Al;
vector<int> Tr, Tn; vector<uint8_t> Tf, Tc;
vector<float> Mn; vector<uint8_t> Mq;     // matrices 3x4 por cfg y nodo; quitar
vector<Bola> bolas; vector<Luz> luces; vector<Portal> portales; vector<V> soles; vector<Rect> dentro;
enum { OCLUYE = 1, TECHO = 2, SINRASTER = 4, VELO = 8 };

static V aplica(const float* m, V p, float w) { return {m[0] * p.x + m[1] * p.y + m[2] * p.z + m[3] * w, m[4] * p.x + m[5] * p.y + m[6] * p.z + m[7] * w, m[8] * p.x + m[9] * p.y + m[10] * p.z + m[11] * w}; }
static V pos(int cfg, int nodo, V p) { return nodo < 0 ? p : aplica(&Mn[(size_t)(cfg * nN + nodo) * 12], p, 1); }
static V vec(int cfg, int nodo, V p) { return nodo < 0 ? p : aplica(&Mn[(size_t)(cfg * nN + nodo) * 12], p, 0); }

template <class T> static void lee(FILE* f, vector<T>& v, size_t n) { v.resize(n); if (n && fread(v.data(), sizeof(T), n, f) != n) { fprintf(stderr, "archivo corto\n"); exit(1); } }

static chrono::steady_clock::time_point T0;
static double seg() { return chrono::duration<double>(chrono::steady_clock::now() - T0).count(); }

// ---------------------------------------------------------------- escenas de Embree
RTCDevice dev;
struct Mundo { RTCScene s; vector<int> tri; };
vector<Mundo> mundos;  // nC cerradas + nC sin techo
static Mundo arma(int cfg, bool abierto) {
  Mundo m;
  for (int t = 0; t < nT; t++) {
    if (!(Tf[t] & OCLUYE)) continue;
    if (abierto && (Tf[t] & TECHO)) continue;
    if (Tn[t] >= 0 && Mq[cfg * nN + Tn[t]]) continue;
    m.tri.push_back(t);
  }
  RTCGeometry g = rtcNewGeometry(dev, RTC_GEOMETRY_TYPE_TRIANGLE);
  float* v = (float*)rtcSetNewGeometryBuffer(g, RTC_BUFFER_TYPE_VERTEX, 0, RTC_FORMAT_FLOAT3, 12, m.tri.size() * 3);
  unsigned* f = (unsigned*)rtcSetNewGeometryBuffer(g, RTC_BUFFER_TYPE_INDEX, 0, RTC_FORMAT_UINT3, 12, m.tri.size());
  for (size_t i = 0; i < m.tri.size(); i++) for (int k = 0; k < 3; k++) {
    V p = pos(cfg, Tn[m.tri[i]], Pv[Tr[3 * m.tri[i] + k]]);
    v[9 * i + 3 * k] = p.x; v[9 * i + 3 * k + 1] = p.y; v[9 * i + 3 * k + 2] = p.z; f[3 * i + k] = 3 * i + k;
  }
  rtcCommitGeometry(g);
  m.s = rtcNewScene(dev);
  rtcSetSceneBuildQuality(m.s, RTC_BUILD_QUALITY_HIGH);
  rtcAttachGeometry(m.s, g); rtcReleaseGeometry(g); rtcCommitScene(m.s);
  return m;
}
struct Golpe { int tri; float t, u, v; bool frente; };
static inline Golpe traza(const Mundo& m, V o, V d, float tmax = 1e5f) {
  RTCRayHit r; r.ray.org_x = o.x; r.ray.org_y = o.y; r.ray.org_z = o.z; r.ray.dir_x = d.x; r.ray.dir_y = d.y; r.ray.dir_z = d.z;
  r.ray.tnear = 0; r.ray.tfar = tmax; r.ray.mask = -1; r.ray.flags = 0; r.ray.time = 0; r.ray.id = 0;
  r.hit.geomID = RTC_INVALID_GEOMETRY_ID; r.hit.instID[0] = RTC_INVALID_GEOMETRY_ID;
  rtcIntersect1(m.s, &r);
  if (r.hit.geomID == RTC_INVALID_GEOMETRY_ID) return {-1, tmax, 0, 0, true};
  return {m.tri[r.hit.primID], r.ray.tfar, r.hit.u, r.hit.v, r.hit.Ng_x * d.x + r.hit.Ng_y * d.y + r.hit.Ng_z * d.z < 0};
}
static inline bool tapado(const Mundo& m, V o, V d, float t) {
  RTCRay r; r.org_x = o.x; r.org_y = o.y; r.org_z = o.z; r.dir_x = d.x; r.dir_y = d.y; r.dir_z = d.z; r.tnear = 0; r.tfar = t; r.mask = -1; r.flags = 0; r.time = 0; r.id = 0;
  rtcOccluded1(m.s, &r);
  return r.tfar < 0;
}

// ---------------------------------------------------------------- texeles finos
struct Texel { V p, n, g; float alb[3]; float area, dist; uint8_t cfg, estado, interior, velo; };  // estado 0 vacío, 1 válido, 2 dentro de otro objeto; velo: tela que deja pasar la luz
// coseno útil hacia d; un velo recibe por las dos caras, mitad y mitad
static inline float cosv(const Texel& e, V d) { float c = dot(d, e.n); return e.velo ? fabsf(c) * .5f : dot(d, e.g) <= 0 ? 0.f : max(0.f, c); }
vector<Texel> tx;

static void rasteriza() {
  tx.assign((size_t)TAM * TAM, Texel{{0, 0, 0}, {0, 1, 0}, {0, 1, 0}, {0, 0, 0}, 0, 1e9f, 0, 0, 0, 0});
  for (int t = 0; t < nT; t++) {
    if (Tf[t] & SINRASTER) continue;
    const int* f = &Tr[3 * t];
    float a[3][2]; for (int k = 0; k < 3; k++) { a[k][0] = Lm[2 * f[k]] - .5f; a[k][1] = Lm[2 * f[k] + 1] - .5f; }
    float ar = (a[1][0] - a[0][0]) * (a[2][1] - a[0][1]) - (a[1][1] - a[0][1]) * (a[2][0] - a[0][0]);
    V p[3], n[3]; int c = Tc[t];
    for (int k = 0; k < 3; k++) { p[k] = pos(c, Tn[t], Pv[f[k]]); n[k] = vec(c, Tn[t], Nv[f[k]]); }
    V g = cruz(p[1] - p[0], p[2] - p[0]); float A = lar(g) * .5f; g = nor(g);
    if (A < 1e-12f) continue;
    float at = fabsf(ar) > .02f ? A / (fabsf(ar) * .5f) : 0;
    int x0 = max(0, (int)floor(min({a[0][0], a[1][0], a[2][0]}) - .75f)), x1 = min(TAM - 1, (int)ceil(max({a[0][0], a[1][0], a[2][0]}) + .75f));
    int y0 = max(0, (int)floor(min({a[0][1], a[1][1], a[2][1]}) - .75f)), y1 = min(TAM - 1, (int)ceil(max({a[0][1], a[1][1], a[2][1]}) + .75f));
    for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) {
      float b[3], d = 0;
      bool in = false;
      if (fabsf(ar) > 1e-9f) {
        b[0] = ((a[1][0] - x) * (a[2][1] - y) - (a[1][1] - y) * (a[2][0] - x)) / ar;
        b[1] = ((a[2][0] - x) * (a[0][1] - y) - (a[2][1] - y) * (a[0][0] - x)) / ar;
        b[2] = 1 - b[0] - b[1];
        in = b[0] >= -1e-4f && b[1] >= -1e-4f && b[2] >= -1e-4f;
      }
      if (!in) {  // punto más cercano del borde
        d = 1e9f; float mb[3] = {1, 0, 0};
        for (int k = 0; k < 3; k++) {
          int j = (k + 1) % 3; float dx = a[j][0] - a[k][0], dy = a[j][1] - a[k][1], l = dx * dx + dy * dy;
          float s = l > 1e-12f ? max(0.f, min(1.f, ((x - a[k][0]) * dx + (y - a[k][1]) * dy) / l)) : 0;
          float ex = a[k][0] + s * dx - x, ey = a[k][1] + s * dy - y, q = ex * ex + ey * ey;
          if (q < d) { d = q; mb[0] = mb[1] = mb[2] = 0; mb[k] = 1 - s; mb[j] = s; }
        }
        d = sqrtf(d); if (d > .72f) continue;
        d += .001f; memcpy(b, mb, sizeof b);
      }
      Texel& e = tx[(size_t)y * TAM + x];
      if (e.estado && e.dist <= d) continue;
      e.dist = d; e.estado = 1; e.cfg = c; e.g = g; e.area = at; e.velo = (Tf[t] & VELO) != 0;
      e.p = p[0] * b[0] + p[1] * b[1] + p[2] * b[2];
      e.n = nor(n[0] * b[0] + n[1] * b[1] + n[2] * b[2]);
      if (dot(e.n, g) < 0.05f) e.n = nor(e.n + g * (0.1f - dot(e.n, g)));
      for (int k = 0; k < 3; k++) e.alb[k] = Al[3 * f[0] + k] * b[0] + Al[3 * f[1] + k] * b[1] + Al[3 * f[2] + k] * b[2];
    }
  }
  // islas sin área propia (barras finas): área aproximada
  // empujar hacia adentro los texeles del borde de cada isla
  vector<V> mov(tx.size(), V{0, 0, 0});
#pragma omp parallel for schedule(static)
  for (int y = 0; y < TAM; y++) for (int x = 0; x < TAM; x++) {
    Texel& e = tx[(size_t)y * TAM + x]; if (!e.estado) continue;
    V s{0, 0, 0}; int k = 0, falta = 0;
    for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) if (i || j) {
      int X = x + i, Y = y + j;
      if (X < 0 || Y < 0 || X >= TAM || Y >= TAM || !tx[(size_t)Y * TAM + X].estado) { falta++; continue; }
      Texel& q = tx[(size_t)Y * TAM + X]; V d = q.p - e.p;
      if (q.cfg != e.cfg || lar(d) > .3f) { falta++; continue; }
      s = s + d; k++;
    }
    if (falta && k) { float l = lar(s); if (l > 1e-5f) mov[(size_t)y * TAM + x] = s * (min(.004f, .3f * l / k) / l); }
  }
  for (size_t i = 0; i < tx.size(); i++) if (tx[i].estado) tx[i].p = tx[i].p + mov[i];
  // bolas imaginarias
  for (auto& b : bolas) for (int j = 0; j < b.lado; j++) for (int i = 0; i < b.lado; i++) {
    float px = b.lado > 1 ? (float)i / (b.lado - 1) * 2 - 1 : 0, pz = b.lado > 1 ? (float)j / (b.lado - 1) * 2 - 1 : 0;
    float y = 1 - fabsf(px) - fabsf(pz);
    if (y < 0) { float a = (1 - fabsf(pz)) * (px >= 0 ? 1 : -1), c = (1 - fabsf(px)) * (pz >= 0 ? 1 : -1); px = a; pz = c; }
    V d = nor({px, y, pz});
    Texel& e = tx[(size_t)(b.y + j) * TAM + b.x + i];
    e.estado = 1; e.dist = 0; e.cfg = b.cfg; e.p = pos(b.cfg, b.nodo, {b.c.x + d.x * b.r, b.c.y + d.y * b.ry, b.c.z + d.z * b.r});
    e.n = e.g = vec(b.cfg, b.nodo, d); e.area = 4 * PI * b.r * b.r / (b.lado * b.lado);
    e.alb[0] = .32f; e.alb[1] = .30f; e.alb[2] = .26f;
  }
  size_t k = 0;
#pragma omp parallel for reduction(+ : k)
  for (size_t i = 0; i < tx.size(); i++) if (tx[i].estado) {
    V q = tx[i].p + tx[i].g * .02f; k++;
    for (auto& r : dentro) if (q.x > r.x0 && q.x < r.x1 && q.z > r.z0 && q.z < r.z1 && q.y < ALTO + .02f && q.y > -.05f) { tx[i].interior = 1; break; }
  }
  printf("  texeles con superficie: %.2f M de %.2f M (%.1fs)\n", k / 1e6, tx.size() / 1e6, seg());
}

// ---------------------------------------------------------------- niveles gruesos
struct Nivel {
  int f, lado; vector<int> id; vector<int> ini, sub;  // id del bloque -> compacto; lista de texeles finos por compacto
  int n() const { return (int)ini.size() - 1; }
};
static Nivel nivel(int f) {
  Nivel L; L.f = f; L.lado = TAM / f; L.id.assign((size_t)L.lado * L.lado, -1); L.ini.push_back(0);
  for (int y = 0; y < L.lado; y++) for (int x = 0; x < L.lado; x++) {
    int k = 0;
    for (int j = 0; j < f; j++) for (int i = 0; i < f; i++) { size_t q = (size_t)(y * f + j) * TAM + x * f + i; if (tx[q].estado == 1) { L.sub.push_back((int)q); k++; } }
    if (k) { L.id[(size_t)y * L.lado + x] = L.n(); L.ini.push_back((int)L.sub.size()); }
  }
  return L;
}
static inline int busca(const Nivel& L, float u, float v) {  // u,v en texeles finos
  int x = min(L.lado - 1, max(0, (int)(u / L.f))), y = min(L.lado - 1, max(0, (int)(v / L.f)));
  int k = L.id[(size_t)y * L.lado + x]; if (k >= 0) return k;
  float mejor = 1e9; 
  for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
    int X = x + i, Y = y + j; if (X < 0 || Y < 0 || X >= L.lado || Y >= L.lado) continue;
    int q = L.id[(size_t)Y * L.lado + X]; if (q < 0) continue;
    float dx = (X + .5f) * L.f - u, dy = (Y + .5f) * L.f - v, d = dx * dx + dy * dy; if (d < mejor) { mejor = d; k = q; }
  }
  return k;
}
static inline int texelDe(const Nivel& L, const Golpe& h) {
  const int* f = &Tr[3 * h.tri]; float w = 1 - h.u - h.v;
  return busca(L, Lm[2 * f[0]] * w + Lm[2 * f[1]] * h.u + Lm[2 * f[2]] * h.v, Lm[2 * f[0] + 1] * w + Lm[2 * f[1] + 1] * h.u + Lm[2 * f[2] + 1] * h.v);
}

// ---------------------------------------------------------------- ventana como fuente (rectángulo esférico, Ureña 2013)
struct RectEsf {
  float x0, x1, y0, y1, z0, b0, b1, k, S;
  RectEsf(V o, const Portal& P) {  // ejes: x -> z del mundo, y -> y, z -> x
    z0 = P.x - o.x; x0 = P.z0 - o.z; x1 = P.z1 - o.z; y0 = P.y0 - o.y; y1 = P.y1 - o.y;
    if (z0 > 0) z0 = -z0;
    V a{x0, y0, z0}, b{x0, y1, z0}, c{x1, y0, z0}, d{x1, y1, z0};
    V n0 = nor(cruz(a, c)), n1 = nor(cruz(c, d)), n2 = nor(cruz(d, b)), n3 = nor(cruz(b, a));
    auto ac = [](float v) { return acosf(max(-1.f, min(1.f, v))); };
    float g0 = ac(-dot(n0, n1)), g1 = ac(-dot(n1, n2)), g2 = ac(-dot(n2, n3)), g3 = ac(-dot(n3, n0));
    b0 = n0.z; b1 = n2.z; k = 2 * PI - g2 - g3; S = g0 + g1 - k;
  }
  V punto(float u, float v, const Portal& P, V o) const {
    float au = u * S + k, fu = (cosf(au) * b0 - b1) / sinf(au), cu = 1 / sqrtf(fu * fu + b0 * b0) * (fu > 0 ? 1.f : -1.f);
    cu = max(-1.f, min(1.f, cu));
    float xu = -(cu * z0) / max(sqrtf(max(0.f, 1 - cu * cu)), 1e-7f); xu = max(x0, min(x1, xu));
    float d = sqrtf(xu * xu + z0 * z0), h0 = y0 / sqrtf(d * d + y0 * y0), h1 = y1 / sqrtf(d * d + y1 * y1), hv = h0 + v * (h1 - h0), h2 = hv * hv;
    float yv = h2 < 1 - 1e-6f ? hv * d / sqrtf(1 - h2) : y1;
    return {P.x, o.y + yv, o.z + xu};
  }
};
static inline int cruzaPortal(V o, V d, float tmax) {  // ¿sale por una ventana antes de tmax?
  if (d.x >= -1e-6f) return -1;
  for (int i = 0; i < nP; i++) {
    const Portal& P = portales[i]; float t = (P.x - o.x) / d.x; if (t <= 0 || t >= tmax) continue;
    float y = o.y + d.y * t, z = o.z + d.z * t; if (y > P.y0 && y < P.y1 && z > P.z0 && z < P.z1) return i;
  }
  return -1;
}
static inline int zonaCielo(V d) { return d.y > .5f ? 0 : d.y > 0 ? 1 : 2; }
static const float VIDRIO = .90f;

// Reúne luz: por cada rayo llama a f(peso, texel grueso o -1 - zona, densidad por m² del rayo). Devuelve fracción de reversos.
static inline float densidad(const Golpe& h, V d, float ce, int c) {  // (cos/pi)·(cos'/d²)
  const int* f = &Tr[3 * h.tri]; V g = nor(cruz(pos(c, Tn[h.tri], Pv[f[1]]) - pos(c, Tn[h.tri], Pv[f[0]]), pos(c, Tn[h.tri], Pv[f[2]]) - pos(c, Tn[h.tri], Pv[f[0]])));
  return max(1e-4f, ce) / PI * fabsf(dot(d, g)) / max(1e-8f, h.t * h.t);
}
template <class F> static float reune(const Mundo& m, const Nivel& C, const Texel& e, bool interior, int N, int M, uint64_t semilla, F f, int cd = -1) {
  V n = e.n, g = e.g; Azar r(semilla); V o = e.p + g * .0015f; int rev = 0; float w = 1.0f / N;
  for (int i = 0; i < N; i++) {
    float u, v; r.r2(i, u, v); V d = coseno(n, u, v);
    float q = dot(d, g); if (q <= 1e-4f) d = nor(d + g * (2 * fabsf(q) + 2e-3f)); if (e.velo && (i & 1)) d = d * -1.f;
    Golpe h = traza(m, o, d);
    if (interior && cruzaPortal(o, d, h.t) >= 0) continue;   // eso lo cuenta el muestreo de ventanas
    if (h.tri < 0) { f(w, -1 - zonaCielo(d), 0.f); continue; }
    if (!h.frente) { if (h.t < .25f) rev++; continue; }
    int k = texelDe(C, h); if (k >= 0) f(w, k, cd >= 0 ? densidad(h, d, cosv(e, d), cd) : 0.f);
  }
  if (interior && M) for (int i = 0; i < nP; i++) {
    const Portal& P = portales[i]; if (o.x <= P.x + .002f) continue;
    float mx = -1e9f;
    for (int c = 0; c < 4; c++) mx = max(mx, dot(n, V{P.x, c & 1 ? P.y1 : P.y0, c & 2 ? P.z1 : P.z0} - o));
    if (mx <= 0 && !e.velo) continue;
    RectEsf R(o, P); if (!(R.S > 1e-5f)) continue;
    int K = max(6, (int)(M * min(1.f, sqrtf(R.S / .35f)))); float wp = R.S / (PI * K) * VIDRIO;
    for (int j = 0; j < K; j++) {
      float u, v; r.r2(j + 7919 * (i + 1), u, v);
      V d = nor(R.punto(u, v, P, o) - o); float c = cosv(e, d); if (c <= 0) continue;
      float tp = (P.x - o.x) / d.x; Golpe h = traza(m, o, d);
      if (h.tri >= 0 && h.t < tp) continue;                    // algo adentro lo tapa: ya contado arriba
      if (h.tri < 0) { f(wp * c, -1 - zonaCielo(d), 0.f); continue; }
      if (!h.frente) continue;
      int k = texelDe(C, h); if (k >= 0) f(wp * c, k, cd >= 0 ? densidad(h, d, c, cd) : 0.f);
    }
  }
  return (float)rev / N;
}

// ---------------------------------------------------------------- lámparas
static float lampara(const Mundo& m, const Luz& L, const Texel& e, int N, Azar& r) {
  V n = e.n, o = e.p + e.g * .0015f; float E = 0;
  if (L.tipo == 2) {  // esfera pareja
    V c = L.p - o; float d2 = dot(c, c), d = sqrtf(d2); if (d > 14) return 0;
    if (d <= L.r * 1.02f) return 0;
    float sm2 = L.r * L.r / d2, cm = sqrtf(max(0.f, 1 - sm2)), rad = L.lm / (4 * PI * PI * L.r * L.r), W = 2 * PI * (1 - cm);
    c = c * (1 / d); if (!e.velo && dot(c, n) < -sqrtf(sm2)) return 0;
    V t, b; base(c, t, b);
    for (int i = 0; i < N; i++) {
      float u, v; r.r2(i, u, v); float ct = 1 - u * (1 - cm), st = sqrtf(max(0.f, 1 - ct * ct)), f = 2 * PI * v;
      V q = nor(t * (st * cosf(f)) + b * (st * sinf(f)) + c * ct); float cs = cosv(e, q); if (cs <= 0) continue;
      if (!tapado(m, o, q, d - L.r * 1.01f)) E += cs;
    }
    return E * rad * W / N;
  }
  V ce = L.tipo == 3 ? L.p + (L.q + L.u) * .5f : L.tipo == 1 ? (L.p + L.q) * .5f : L.p; float lj = lar(ce - o) - (L.tipo == 1 ? lar(L.q - L.p) * .5f : L.tipo == 3 ? lar(L.q + L.u) * .5f : 0.f);
  if (lj > 14) return 0;
  if (L.tipo == 1) N *= lj < 2.5f ? 4 : 2; else if (L.tipo == 3) N *= 2;
  float I0 = L.tipo == 0 ? L.lm * (L.haz + 1) / (2 * PI) : L.lm / PI, h = L.tipo == 0 ? L.haz : 1; V t, b; base(L.d, t, b);
  for (int i = 0; i < N; i++) {
    float u, v; r.r2(i, u, v); V q;
    if (L.tipo == 0) { float a = L.r * sqrtf(u), f = 2 * PI * v; q = L.p + t * (a * cosf(f)) + b * (a * sinf(f)); }
    else if (L.tipo == 3) q = L.p + L.q * u + L.u * v;
    else { float s = (i + v) / N; q = L.p * (1 - s) + L.q * s; }
    V d = q - o; float d2 = dot(d, d), l = sqrtf(d2); if (l < 1e-3f) continue;
    d = d * (1 / l); float cs = cosv(e, d), cl = -dot(d, L.d); if (cs <= 0 || cl <= 0) continue;
    if (!tapado(m, o, d, l - .004f)) E += I0 * powf(cl, h) * cs / max(d2, .0009f);
  }
  return E / N;
}

// ---------------------------------------------------------------- filtro y relleno
// Suaviza el ruido con los vecinos reales en el espacio (así no se notan los cortes entre islas del mapa)
static void filtra(const Nivel& L, vector<float>& img, int nc, float mult, float rmin, float rmax, float sig, int pasadas = 1) {
  int n = L.n(); vector<V> P(n), N(n); vector<float> R(n); vector<uint8_t> cf(n);
#pragma omp parallel for schedule(static)
  for (int k = 0; k < n; k++) {
    V p{0, 0, 0}, q{0, 0, 0}; float a = 0; int c = L.ini[k + 1] - L.ini[k];
    for (int i = L.ini[k]; i < L.ini[k + 1]; i++) { const Texel& e = tx[L.sub[i]]; p = p + e.p; q = q + e.n; a += e.area; }
    P[k] = p * (1.0f / c); N[k] = nor(q); R[k] = max(rmin, min(rmax, mult * sqrtf(a / c) * L.f)); cf[k] = tx[L.sub[L.ini[k]]].cfg;
  }
  V mi{1e9, 1e9, 1e9}, ma{-1e9, -1e9, -1e9};
  for (auto& p : P) { mi = {min(mi.x, p.x), min(mi.y, p.y), min(mi.z, p.z)}; ma = {max(ma.x, p.x), max(ma.y, p.y), max(ma.z, p.z)}; }
  float h = rmax; int nx = (int)((ma.x - mi.x) / h) + 1, ny = (int)((ma.y - mi.y) / h) + 1, nz = (int)((ma.z - mi.z) / h) + 1;
  auto cel = [&](V p) { return ((int)((p.y - mi.y) / h) * nz + (int)((p.z - mi.z) / h)) * nx + (int)((p.x - mi.x) / h); };
  vector<int> ini((size_t)nx * ny * nz + 1, 0), ord(n);
  for (auto& p : P) ini[cel(p) + 1]++;
  for (size_t i = 1; i < ini.size(); i++) ini[i] += ini[i - 1];
  { vector<int> w(ini.begin(), ini.end() - 1); for (int k = 0; k < n; k++) ord[w[cel(P[k])]++] = k; }
  int gr = nc / 3;
  for (int ps = 0; ps < pasadas; ps++) {
    vector<float> o(img.size());
#pragma omp parallel for schedule(dynamic, 512)
    for (int k = 0; k < n; k++) {
      const float* c = &img[(size_t)k * nc]; float* r = &o[(size_t)k * nc]; float sw[80], lc[80]; V p = P[k], q = N[k]; float rk = R[k], is = 2 / (rk * rk);
      for (int g = 0; g < gr; g++) { lc[g] = c[3 * g] + c[3 * g + 1] + c[3 * g + 2]; sw[g] = 1; }
      for (int t = 0; t < nc; t++) r[t] = c[t];
      int x0 = max(0, (int)((p.x - rk - mi.x) / h)), x1 = min(nx - 1, (int)((p.x + rk - mi.x) / h)), y0 = max(0, (int)((p.y - rk - mi.y) / h)), y1 = min(ny - 1, (int)((p.y + rk - mi.y) / h)), z0 = max(0, (int)((p.z - rk - mi.z) / h)), z1 = min(nz - 1, (int)((p.z + rk - mi.z) / h));
      for (int y = y0; y <= y1; y++) for (int z = z0; z <= z1; z++) for (int i = ini[((size_t)y * nz + z) * nx + x0]; i < ini[((size_t)y * nz + z) * nx + x1 + 1]; i++) {
        int j = ord[i]; V d = P[j] - p; float d2 = dot(d, d); if (d2 > rk * rk || j == k || cf[j] != cf[k]) continue;
        float nn = dot(q, N[j]); if (nn < .85f) continue;
        float pl = fabsf(dot(d, q)); if (pl > .004f + .2f * sqrtf(d2)) continue;
        float w = expf(-d2 * is - (1 - nn) * 30); const float* e = &img[(size_t)j * nc];
        for (int g = 0; g < gr; g++) { float le = e[3 * g] + e[3 * g + 1] + e[3 * g + 2], dl = (le - lc[g]) / (sig * (le + lc[g]) * .5f + 1e-9f), ww = w * max(0.f, 1 - dl * dl * .25f); ww *= ww; sw[g] += ww; for (int t = 0; t < 3; t++) r[3 * g + t] += e[3 * g + t] * ww; }
      }
      for (int g = 0; g < gr; g++) for (int t = 0; t < 3; t++) r[3 * g + t] /= sw[g];
    }
    img.swap(o);
  }
}
// Escribe imagen completa rellenando huecos hacia afuera (jala-empuja)
static void escribe(const string& nom, const Nivel& L, const vector<float>& img, int nc) {
  int W = L.lado; FILE* f = fopen(nom.c_str(), "wb"); if (!f) { perror(nom.c_str()); exit(1); }
  int cab[3] = {W, W, nc}; fwrite(cab, 4, 3, f);
  vector<vector<float>> pis; vector<int> lados;
  vector<float> a((size_t)W * W * (nc + 1), 0.f);
#pragma omp parallel for
  for (int i = 0; i < W * W; i++) if (L.id[i] >= 0) { for (int c = 0; c < nc; c++) a[(size_t)i * (nc + 1) + c] = img[(size_t)L.id[i] * nc + c]; a[(size_t)i * (nc + 1) + nc] = 1; }
  // orilla: cada texel vacío toma la luz de la isla que de verdad tiene más cerca (medida en texeles finos),
  // así el filtrado bilineal de una pared no recibe la luz de la isla vecina
  {
    int n = L.n(); vector<float> cx(4 * (size_t)n);
#pragma omp parallel for
    for (int k = 0; k < n; k++) { float b[4] = {1e9f, 1e9f, -1e9f, -1e9f}; for (int i = L.ini[k]; i < L.ini[k + 1]; i++) { float X = L.sub[i] % TAM + .5f, Y = L.sub[i] / TAM + .5f; b[0] = min(b[0], X); b[1] = min(b[1], Y); b[2] = max(b[2], X); b[3] = max(b[3], Y); } for (int c = 0; c < 4; c++) cx[4 * (size_t)k + c] = b[c]; }
    vector<float> b = a;
#pragma omp parallel for
    for (int y = 0; y < W; y++) for (int x = 0; x < W; x++) {
      size_t i = (size_t)y * W + x; if (L.id[i] >= 0) continue;
      float X = (x + .5f) * L.f, Y = (y + .5f) * L.f, d[9], dm = 1e9f; int q[9], m = 0;
      for (int j = -1; j <= 1; j++) for (int k = -1; k <= 1; k++) { int U = x + k, V_ = y + j; if (U < 0 || V_ < 0 || U >= W || V_ >= W) continue; int e = L.id[(size_t)V_ * W + U]; if (e < 0) continue; const float* c = &cx[4 * (size_t)e]; float dx = max(0.f, max(c[0] - X, X - c[2])), dy = max(0.f, max(c[1] - Y, Y - c[3])); d[m] = sqrtf(dx * dx + dy * dy); dm = min(dm, d[m]); q[m++] = e; }
      if (!m) continue;
      float sw = 0; float* o = &b[i * (nc + 1)]; for (int k = 0; k < m; k++) if (d[k] < dm + .6f) { sw++; for (int c = 0; c < nc; c++) o[c] += img[(size_t)q[k] * nc + c]; }
      for (int c = 0; c < nc; c++) o[c] /= sw; o[nc] = 1;
    }
    a.swap(b);
  }
  for (int p = 0; p < 2; p++) {
    vector<float> b = a;
#pragma omp parallel for
    for (int y = 0; y < W; y++) for (int x = 0; x < W; x++) {
      size_t i = (size_t)(y * W + x) * (nc + 1); if (a[i + nc] > 0) continue;
      float s = 0; vector<float> q(nc, 0.f);
      for (int j = -1; j <= 1; j++) for (int k = -1; k <= 1; k++) { int X = x + k, Y = y + j; if (X < 0 || Y < 0 || X >= W || Y >= W) continue; size_t e = (size_t)(Y * W + X) * (nc + 1); if (a[e + nc] > 0) { float w = (j && k) ? .5f : 1.f; s += w; for (int c = 0; c < nc; c++) q[c] += a[e + c] * w; } }
      if (s > 0) { for (int c = 0; c < nc; c++) b[i + c] = q[c] / s; b[i + nc] = 1; }
    }
    a.swap(b);
  }
  pis.push_back(a); lados.push_back(W);
  while (lados.back() > 1) {
    int w = lados.back() / 2; const vector<float>& s = pis.back(); vector<float> d((size_t)w * w * (nc + 1), 0.f); int W2 = lados.back();
#pragma omp parallel for
    for (int y = 0; y < w; y++) for (int x = 0; x < w; x++) { float* o = &d[(size_t)(y * w + x) * (nc + 1)]; for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++) { const float* e = &s[(size_t)((2 * y + j) * W2 + 2 * x + i) * (nc + 1)]; if (e[nc] > 0) for (int c = 0; c <= nc; c++) o[c] += c < nc ? e[c] : 1; } if (o[nc] > 0) { for (int c = 0; c < nc; c++) o[c] /= o[nc]; o[nc] = 1; } }
    pis.push_back(d); lados.push_back(w);
  }
  for (int l = (int)pis.size() - 2; l >= 0; l--) {
    int w = lados[l], w2 = lados[l + 1]; vector<float>&d = pis[l], &s = pis[l + 1];
#pragma omp parallel for
    for (int y = 0; y < w; y++) for (int x = 0; x < w; x++) { float* o = &d[(size_t)(y * w + x) * (nc + 1)]; if (o[nc] > 0) continue; const float* e = &s[(size_t)((y / 2) * w2 + x / 2) * (nc + 1)]; for (int c = 0; c < nc; c++) o[c] = e[c]; o[nc] = 1; }
  }
  vector<float> z((size_t)W * W * nc);
#pragma omp parallel for
  for (int i = 0; i < W * W; i++) for (int c = 0; c < nc; c++) z[(size_t)i * nc + c] = pis[0][(size_t)i * (nc + 1) + c];
  fwrite(z.data(), 4, z.size(), f); fclose(f);
}

static bool carga(const string& ent) {
  FILE* f = fopen(ent.c_str(), "rb"); if (!f) { perror("escena"); return false; }
  int cab[13]; if (fread(cab, 4, 13, f) != 13) return false;
  nV = cab[0]; nT = cab[1]; nC = cab[2]; TAM = cab[3]; nB = cab[4]; nL = cab[5]; nG = cab[6]; nP = cab[7]; nS = cab[8]; nN = cab[9]; nR = cab[10]; ALTO = cab[11] / 1000.f; MANCHAS = cab[12];
  lee(f, Pv, nV); lee(f, Nv, nV); lee(f, Lm, 2 * nV); lee(f, Al, 3 * nV); lee(f, Tr, 3 * nT); lee(f, Tn, nT); lee(f, Tf, nT); lee(f, Tc, nT);
  lee(f, Mn, (size_t)nC * nN * 12); lee(f, Mq, nC * nN);
  static_assert(sizeof(Bola) == 40, "bola"); static_assert(sizeof(Luz) == 72, "luz");
  lee(f, bolas, nB); lee(f, luces, nL); lee(f, portales, nP); lee(f, soles, nS); lee(f, dentro, nR); fclose(f);
  return true;
}

#ifndef SOLO_BASE
int main(int argc, char** argv) {
  T0 = chrono::steady_clock::now();
  string ent = argv[1], sal = argv[2]; float Q = argc > 3 ? atof(argv[3]) : 1; string que = argc > 4 ? argv[4] : "cielo,abierto,lamparas,sol";
  if (!carga(ent)) return 1;
  dev = rtcNewDevice("threads=4");
  rasteriza();
  for (int a = 0; a < 2; a++) for (int c = 0; c < nC; c++) mundos.push_back(arma(c, a));
  printf("  %d mundos listos, %zu tri que tapan (%.1fs)\n", (int)mundos.size(), mundos[0].tri.size(), seg());
  // texeles dentro de otros objetos
  {
    Nivel vac; vac.f = 4; vac.lado = TAM / 4; vac.id.assign((size_t)vac.lado * vac.lado, -1); vac.ini = {0};
    size_t mal = 0;
#pragma omp parallel for schedule(dynamic, 4096) reduction(+ : mal)
    for (size_t i = 0; i < tx.size(); i++) if (tx[i].estado == 1) {
      Texel& e = tx[i]; const Mundo& m = mundos[e.cfg]; Azar r(i * 31 + 7); V o = e.p + e.g * .0015f; int rev = 0, N = 14;
      for (int k = 0; k < N; k++) { float u, v; r.r2(k, u, v); V d = coseno(e.g, u, v); Golpe h = traza(m, o, d); if (h.tri >= 0 && !h.frente) rev++; }
      if (rev > N * .45f && !e.velo) { e.estado = 2; mal++; }
    }
    printf("  texeles tapados por otros objetos: %.0f k (%.1fs)\n", mal / 1e3, seg());
  }
  Nivel F = nivel(1), M2 = nivel(2), C = nivel(4);
  int n = C.n(); printf("  niveles: %d / %d / %d (%.1fs)\n", F.n(), M2.n(), n, seg());
  bool hC = que.find("cielo") != string::npos, hA = que.find("abierto") != string::npos, hL = que.find("lamparas") != string::npos, hS = que.find("sol") != string::npos;
  vector<float> alb(3 * n), are(n); vector<uint8_t> inte(n), cfg(n);
  for (int k = 0; k < n; k++) { float a[3] = {0, 0, 0}, s = 0; int c = C.ini[k + 1] - C.ini[k]; for (int i = C.ini[k]; i < C.ini[k + 1]; i++) { Texel& e = tx[C.sub[i]]; for (int q = 0; q < 3; q++) a[q] += e.alb[q]; s += e.area; } for (int q = 0; q < 3; q++) alb[3 * k + q] = a[q] / c; are[k] = s; inte[k] = tx[C.sub[C.ini[k]]].interior; cfg[k] = tx[C.sub[C.ini[k]]].cfg; }

  // canales gruesos: 0..2 cielo por zona, 3 abierto, luego lámparas, luego soles
  int nz = 4, ch = nz + nG + nS, nf = ch * 3;
  vector<float> Dz((size_t)n * nz, 0.f), Dl((size_t)n * nG, 0.f), Ds((size_t)n * nS, 0.f);
  int N1 = max(32, (int)(512 * Q)), Mp = max(12, (int)(72 * Q));
  // rayos guardados para los rebotes (cerrado y sin techo)
  int NR = max(64, (int)(448 * Q)), NRa = max(48, (int)(224 * Q));
  struct Enlace { int k; float w, r; };
  vector<vector<Enlace>> Ec(n), Ea(n);
#pragma omp parallel for schedule(dynamic, 256)
  for (int k = 0; k < n; k++) {
    int nk = C.ini[k + 1] - C.ini[k]; int partes = min(nk, 4); 
    auto& ec = Ec[k]; auto& ea = Ea[k]; ec.reserve(NR);
    for (int s = 0; s < partes; s++) {
      const Texel& e = tx[C.sub[C.ini[k] + (s * nk) / partes]]; float w = 1.0f / partes;
      reune(mundos[e.cfg], C, e, inte[k], NR / partes, Mp / partes + 1, (uint64_t)k * 8 + s, [&](float p, int h, float r) { if (h < 0) Dz[(size_t)k * nz + (-1 - h)] += p * w; else ec.push_back({h, p * w, r}); }, e.cfg);
      if (hA) reune(mundos[nC + e.cfg], C, e, false, NRa / partes, 0, (uint64_t)k * 8 + s + 4, [&](float p, int h, float) { if (h < 0) { if (h > -3) Dz[(size_t)k * nz + 3] += p * w * (h == -1 ? 1.0f : .85f); } else ea.push_back({h, p * w, 0}); });
    }
  }
  size_t ne = 0; for (auto& e : Ec) ne += e.size(); printf("  enlaces de rebote: %.0f M (%.1fs)\n", ne / 1e6, seg());
  if (hL) {
    int ns = max(4, (int)(16 * Q));
#pragma omp parallel for schedule(dynamic, 256)
    for (int k = 0; k < n; k++) { const Texel& e = tx[C.sub[C.ini[k] + (C.ini[k + 1] - C.ini[k]) / 2]]; Azar r(k * 977ull + 5); for (auto& L : luces) Dl[(size_t)k * nG + L.grupo] += lampara(mundos[e.cfg], L, e, ns, r); }
    printf("  luz directa de lámparas (%.1fs)\n", seg());
  }
  // sol directo por texel grueso (promedio de sus texeles finos)
  if (hS) {
#pragma omp parallel for schedule(dynamic, 256)
    for (int k = 0; k < n; k++) for (int s = 0; s < nS; s++) {
      float a = 0; int nk = C.ini[k + 1] - C.ini[k];
      for (int i = C.ini[k]; i < C.ini[k + 1]; i++) { const Texel& e = tx[C.sub[i]]; float c = cosv(e, soles[s]); if (c <= 0) continue; V o = e.p + e.g * .0015f; if (!tapado(mundos[e.cfg], o, soles[s], 1e5f)) a += c * (inte[k] ? VIDRIO : 1.f); }
      Ds[(size_t)k * nS + s] = a / nk;
    }
    escribe(sal + "/directo.f32", C, Ds, nS);
    printf("  sol directo en %d direcciones (%.1fs)\n", nS, seg());
  }
  // primer rebote del sol. Dos muestreos combinados (heurística de balance): los rayos guardados y puntos dentro de las manchas de sol
  vector<float> Is;
  if (hS) {
    Is.assign((size_t)n * nS * 3, 0.f);
    vector<float> lum(n); for (int k = 0; k < n; k++) lum[k] = max(1e-4f, (alb[3 * k] + alb[3 * k + 1] + alb[3 * k + 2]) / 3);
    // orden espacial (Morton) para que el muestreo sistemático quede bien repartido
    vector<int> ord(n); vector<uint64_t> mo(n);
    for (int k = 0; k < n; k++) { ord[k] = k; V p = tx[C.sub[C.ini[k]]].p; uint64_t z = 0; unsigned q[3] = {(unsigned)((p.x + 5) * 50), (unsigned)((p.z + 2) * 50), (unsigned)((p.y + 2) * 50)}; for (int b = 0; b < 12; b++) for (int j = 0; j < 3; j++) z |= (uint64_t)(q[j] >> b & 1) << (3 * b + j); mo[k] = z; }
    sort(ord.begin(), ord.end(), [&](int x, int y) { return mo[x] < mo[y]; });
    struct Man { vector<int> id; vector<float> ac; float tot; };
    vector<Man> man(nS);
#pragma omp parallel for schedule(dynamic, 1)
    for (int s = 0; s < nS; s++) { Man& m = man[s]; m.tot = 0; for (int k : ord) if (inte[k] && cfg[k] == 0 && are[k] > 0) { float w = Ds[(size_t)k * nS + s] * are[k] * lum[k]; if (w <= 0) continue; m.tot += w; m.id.push_back(k); m.ac.push_back(m.tot); } }
    int M = max(16, (int)(72 * Q));
#pragma omp parallel for schedule(dynamic, 128)
    for (int k = 0; k < n; k++) {
      Azar r(k * 7919ull + 3); int nk = C.ini[k + 1] - C.ini[k]; float* o = &Is[(size_t)k * nS * 3];
      vector<float> pa(nS); for (int s = 0; s < nS; s++) pa[s] = man[s].tot > 0 ? M / man[s].tot : 0;
      for (auto& e : Ec[k]) {
        const float* D = &Ds[(size_t)e.k * nS]; float a[3] = {alb[3 * e.k] * e.w, alb[3 * e.k + 1] * e.w, alb[3 * e.k + 2] * e.w};
        bool mez = inte[k] && inte[e.k] && cfg[e.k] == 0; float A = NR * e.r, l = lum[e.k];
        for (int s = 0; s < nS; s++) { if (D[s] <= 0) continue; float w = mez ? A / (A + D[s] * l * pa[s]) : 1.f; w *= D[s]; o[3 * s] += a[0] * w; o[3 * s + 1] += a[1] * w; o[3 * s + 2] += a[2] * w; }
      }
      if (!inte[k]) continue;
      for (int s = 0; s < nS; s++) {
        Man& m = man[s]; if (m.id.empty()) continue;
        float u0 = r.f(); size_t j = 0;
        for (int i = 0; i < M; i++) {
          float q = (i + u0) / M * m.tot; if (i == 0) j = lower_bound(m.ac.begin(), m.ac.end(), q) - m.ac.begin(); else while (j + 1 < m.ac.size() && m.ac[j] < q) j++;
          j = min(j, m.id.size() - 1); int h = m.id[j]; if (h == k) continue;
          const Texel& e = tx[C.sub[C.ini[k] + (i * 7 + s) % nk]]; int nh = C.ini[h + 1] - C.ini[h]; const Texel& y = tx[C.sub[C.ini[h] + (int)(r.f() * nh) % nh]];
          V og = e.p + e.g * .0015f, dd = (y.p + y.g * .002f) - og; float d2 = dot(dd, dd), l = sqrtf(d2); if (l < 1e-4f) continue; dd = dd * (1 / l);
          float cx = cosv(e, dd), cy = -dot(dd, y.g); if (cx <= 0 || cy <= 0) continue;
          float rr = cx * cy / (PI * d2), pA = Ds[(size_t)h * nS + s] * lum[h] / m.tot, g = Ds[(size_t)h * nS + s] * rr / (NR * rr + M * pA);
          if (tapado(mundos[e.cfg], og, dd, l - .003f)) continue;
          for (int c = 0; c < 3; c++) o[3 * s + c] += g * alb[3 * h + c];
        }
      }
    }
    printf("  primer rebote del sol (%.1fs)\n", seg());
  }
  // rebotes: B = albedo * (directa + indirecta)
  vector<float> B((size_t)n * nf, 0.f), I((size_t)n * nf, 0.f);
  auto radios = [&](bool primera) {
#pragma omp parallel for schedule(static)
    for (int k = 0; k < n; k++) for (int c = 0; c < ch; c++) for (int q = 0; q < 3; q++) {
      size_t a = (size_t)k * nf + c * 3 + q; float e;
      if (c < nz) e = Dz[(size_t)k * nz + c] + I[a]; else if (c < nz + nG) e = Dl[(size_t)k * nG + c - nz] + I[a];
      else e = hS ? Is[((size_t)k * nS + c - nz - nG) * 3 + q] + I[a] : 0;
      B[a] = e * alb[3 * k + q];
    }
  };
  radios(true);
  int rebotes = 6;
  for (int it = 0; it < rebotes; it++) {
    vector<float> J((size_t)n * nf, 0.f);
#pragma omp parallel for schedule(dynamic, 128)
    for (int k = 0; k < n; k++) {
      float* o = &J[(size_t)k * nf];
      for (auto& e : Ec[k]) { const float* b = &B[(size_t)e.k * nf]; float w = e.w;
        for (int c = 0; c < 9; c++) o[c] += w * b[c];
        for (int c = 12; c < nf; c++) o[c] += w * b[c]; }
      for (auto& e : Ea[k]) { const float* b = &B[(size_t)e.k * nf]; for (int c = 9; c < 12; c++) o[c] += e.w * b[c]; }
    }
    I.swap(J); radios(false);
  }
  printf("  %d rebotes en %d canales (%.1fs)\n", rebotes, ch, seg());
  { FILE* g = fopen((sal + "/resumen.txt").c_str(), "w"); for (int c = 0; c < ch; c++) { double s = 0; for (int k = 0; k < n; k++) if (inte[k] && cfg[k] == 0) s += I[(size_t)k * nf + c * 3 + 1]; fprintf(g, "%d %.6g\n", c, s / n); } fclose(g); }

  if (hS) {  // el sol queda en el nivel grueso
    vector<float> o((size_t)n * nS * 3);
#pragma omp parallel for
    for (int k = 0; k < n; k++) for (int c = 0; c < nS * 3; c++) o[(size_t)k * nS * 3 + c] = Is[(size_t)k * nS * 3 + c] + I[(size_t)k * nf + (nz + nG) * 3 + c];
    filtra(C, o, nS * 3, 2.6f, .06f, .24f, .30f); escribe(sal + "/sol.f32", C, o, nS * 3);
    printf("  sol guardado (%.1fs)\n", seg());
  }
  if (hL) {
    int m = M2.n(), ns = max(6, (int)(24 * Q)), N = max(48, (int)(224 * Q)); vector<float> o((size_t)m * nG * 3, 0.f);
    // Las tiras LED escondidas y los apliques pintan una mancha pequeña y muy brillante que casi ningún rayo encuentra:
    // esas manchas se muestrean aparte y se combinan con los rayos (heurística de balance) para que no dejen puntos
    int Mb = max(16, (int)(64 * Q)); auto lum = [&](int k) { return max(1e-4f, (alb[3 * k] + alb[3 * k + 1] + alb[3 * k + 2]) / 3); };
    struct Mancha { int g; bool ad; V c; vector<int> bi; vector<float> ba; float bt; }; vector<Mancha> man;
    for (int g = 0; g < nG; g++) if (MANCHAS >> g & 1) {
      Mancha q; q.g = g; q.ad = false; q.bt = 0; q.c = {0, 0, 0}; float lt = 0;
      for (auto& L : luces) if (L.grupo == g) { q.c = q.c + L.p * L.lm; lt += L.lm; for (auto& r : dentro) if (L.p.x > r.x0 && L.p.x < r.x1 && L.p.z > r.z0 && L.p.z < r.z1) q.ad = true; }
      if (lt <= 0) continue;
      q.c = q.c * (1 / lt);
      vector<pair<uint64_t, int>> v; for (int k = 0; k < n; k++) if ((bool)inte[k] == q.ad && cfg[k] == 0 && Dl[(size_t)k * nG + g] > 0) { V p = tx[C.sub[C.ini[k]]].p; uint64_t z = 0; unsigned w[3] = {(unsigned)((p.x + 5) * 50), (unsigned)((p.z + 2) * 50), (unsigned)((p.y + 2) * 50)}; for (int b = 0; b < 12; b++) for (int j = 0; j < 3; j++) z |= (uint64_t)(w[j] >> b & 1) << (3 * b + j); v.push_back({z, k}); }
      sort(v.begin(), v.end()); for (auto& e : v) { q.bt += Dl[(size_t)e.second * nG + g] * are[e.second] * lum(e.second); q.bi.push_back(e.second); q.ba.push_back(q.bt); }
      if (q.bt > 0) man.push_back(q);
    }
    printf("  manchas de luz: %zu grupos (%.1fs)\n", man.size(), seg());
#pragma omp parallel for schedule(dynamic, 256)
    for (int k = 0; k < m; k++) {
      int nk = M2.ini[k + 1] - M2.ini[k], pa = min(nk, 2); float* r = &o[(size_t)k * nG * 3];
      for (int s = 0; s < pa; s++) {
        const Texel& e = tx[M2.sub[M2.ini[k] + (s * nk) / pa + (pa > 1 && s ? nk % 2 : 0)]]; float w = 1.0f / pa; Azar a(k * 3511ull + s); const Mundo& mu = mundos[e.cfg];
        for (auto& L : luces) { float v = lampara(mu, L, e, ns / pa, a) * w; for (int c = 0; c < 3; c++) r[L.grupo * 3 + c] += v; }
        int nr = N / pa, mb = max(8, Mb / pa); const Mancha* ac[32]; float pb[32]; int na = 0;
        for (auto& q : man) if (q.ad == (bool)e.interior && lar(q.c - e.p) < 11) { ac[na] = &q; pb[na++] = mb / q.bt; }
        reune(mu, C, e, e.interior, nr, 12, (uint64_t)k * 4 + s + 99991, [&](float p, int h, float rr) {
          if (h < 0) return;
          const float* b = &B[(size_t)h * nf + nz * 3]; for (int c = 0; c < nG * 3; c++) r[c] += p * w * b[c];
          if (na && cfg[h] == 0 && (bool)inte[h] == (bool)e.interior) for (int i = 0; i < na; i++) { int g = ac[i]->g; float D = Dl[(size_t)h * nG + g]; if (D <= 0) continue; float A = nr * rr, f = 1 - A / (A + D * lum(h) * pb[i]); for (int c = 0; c < 3; c++) r[g * 3 + c] -= p * w * alb[3 * h + c] * D * f; }
        }, na ? e.cfg : -1);
        for (int z = 0; z < na; z++) {
          const Mancha& q0 = *ac[z]; int g = q0.g; float u0 = a.f(); size_t j = 0;
          for (int i = 0; i < mb; i++) {
            float q = (i + u0) / mb * q0.bt; if (i == 0) j = lower_bound(q0.ba.begin(), q0.ba.end(), q) - q0.ba.begin(); else while (j + 1 < q0.ba.size() && q0.ba[j] < q) j++;
            j = min(j, q0.bi.size() - 1); int h = q0.bi[j], nh = C.ini[h + 1] - C.ini[h]; const Texel& y = tx[C.sub[C.ini[h] + (int)(a.f() * nh) % nh]];
            V og = e.p + e.g * .0015f, dd = (y.p + y.g * .002f) - og; float d2 = dot(dd, dd), l = sqrtf(d2); if (l < 1e-3f) continue; dd = dd * (1 / l);
            float cx = cosv(e, dd), cy = -dot(dd, y.g); if (cx <= 0 || cy <= 0) continue;
            float D = Dl[(size_t)h * nG + g], rr = cx * cy / (PI * d2), gg = D * rr / (nr * rr + D * lum(h) * pb[z]); if (tapado(mu, og, dd, l - .003f)) continue;
            for (int c = 0; c < 3; c++) r[g * 3 + c] += w * gg * alb[3 * h + c];
          }
        }
      }
    }
    printf("  lámparas a resolución media (%.1fs)\n", seg());
    filtra(M2, o, nG * 3, 3.0f, .04f, .16f, .30f); escribe(sal + "/lamparas.f32", M2, o, nG * 3);
    printf("  lámparas guardadas (%.1fs)\n", seg());
  }
  if (hC) {
    int m = F.n(), N = max(48, (int)(208 * Q)), Mf = max(12, (int)(56 * Q)); vector<float> o((size_t)m * 9, 0.f);
#pragma omp parallel for schedule(dynamic, 512)
    for (int k = 0; k < m; k++) { const Texel& e = tx[F.sub[k]]; float* r = &o[(size_t)k * 9];
      reune(mundos[e.cfg], C, e, e.interior, N, Mf, (uint64_t)k + 7777777, [&](float p, int h, float) { if (h < 0) { for (int c = 0; c < 3; c++) r[(-1 - h) * 3 + c] += p; } else { const float* b = &B[(size_t)h * nf]; for (int c = 0; c < 9; c++) r[c] += p * b[c]; } }); }
    printf("  cielo a resolución completa (%.1fs)\n", seg());
    filtra(F, o, 9, 3.6f, .035f, .12f, .30f); escribe(sal + "/cielo.f32", F, o, 9);
    printf("  cielo guardado (%.1fs)\n", seg());
  }
  if (hA) {
    int m = F.n(), N = max(48, (int)(144 * Q)); vector<float> o((size_t)m * 3, 0.f);
#pragma omp parallel for schedule(dynamic, 512)
    for (int k = 0; k < m; k++) { const Texel& e = tx[F.sub[k]]; float* r = &o[(size_t)k * 3];
      reune(mundos[nC + e.cfg], C, e, false, N, 0, (uint64_t)k + 5555555, [&](float p, int h, float) { if (h < 0) { if (h > -3) for (int c = 0; c < 3; c++) r[c] += p * (h == -1 ? 1.f : .85f); } else { const float* b = &B[(size_t)h * nf + 9]; for (int c = 0; c < 3; c++) r[c] += p * b[c]; } }); }
    filtra(F, o, 3, 3.6f, .035f, .12f, .30f); escribe(sal + "/abierto.f32", F, o, 3);
    printf("  cielo abierto guardado (%.1fs)\n", seg());
  }
  return 0;
}
#endif
