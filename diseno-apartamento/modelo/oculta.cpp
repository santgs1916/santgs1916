// Qué piezas se ven desde cada sitio del apartamento y qué puerta o cajón deja ver lo que está guardado (Embree).
// Con esto el visor dibuja solo lo que hace falta en cada momento.
//   oculta entrada.bin salida.bin rayos_por_celda rayos_por_nodo
#include <embree4/rtcore.h>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <omp.h>
using namespace std;

struct Azar { uint64_t s; Azar(uint64_t k) : s(k * 0x9e3779b97f4a7c15ull + 77) {} float f() { s += 0x9e3779b97f4a7c15ull; uint64_t z = s; z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ull; z = (z ^ (z >> 27)) * 0x94d049bb133111ebull; return ((z ^ (z >> 31)) >> 40) * (1.f / 16777216.f); } };

int nV, nT, nP, nN, nC;
vector<float> V, M, O, B;          // vértices, matriz de cada nodo hacia su otra pose, sitios libres (x, z, y0, y1), caja de cada nodo (6)
vector<int> T, PT, NT, RQ, C;      // triángulos, pieza y nodo de cada uno, nodo previo (o -1), dónde empiezan los sitios de cada celda
vector<uint8_t> CL;                // triángulo transparente

template <class T_> void lee(FILE* f, vector<T_>& v, size_t n) { v.resize(n); if (fread(v.data(), sizeof(T_), n, f) != n) { fprintf(stderr, "entrada corta\n"); exit(1); } }

struct Mundo { RTCScene sc; vector<int> t; };
RTCDevice dev;

// arma una escena con los triángulos de los nodos elegidos; alt[n] = en su otra pose
Mundo arma(const vector<int>& tris, const vector<uint8_t>& alt, RTCBuildQuality q) {
  Mundo m; m.t = tris; m.sc = rtcNewScene(dev); rtcSetSceneBuildQuality(m.sc, q);
  if (!tris.empty()) {
    RTCGeometry g = rtcNewGeometry(dev, RTC_GEOMETRY_TYPE_TRIANGLE);
    float* v = (float*)rtcSetNewGeometryBuffer(g, RTC_BUFFER_TYPE_VERTEX, 0, RTC_FORMAT_FLOAT3, 12, tris.size() * 3);
    unsigned* x = (unsigned*)rtcSetNewGeometryBuffer(g, RTC_BUFFER_TYPE_INDEX, 0, RTC_FORMAT_UINT3, 12, tris.size());
#pragma omp parallel for
    for (size_t i = 0; i < tris.size(); i++) for (int k = 0; k < 3; k++) {
      const float* p = &V[3 * T[3 * tris[i] + k]]; float* o = v + 9 * i + 3 * k; int n = NT[tris[i]]; x[3 * i + k] = 3 * i + k;
      if (n >= 0 && alt[n]) { const float* a = &M[16 * n]; for (int r = 0; r < 3; r++) o[r] = a[4 * r] * p[0] + a[4 * r + 1] * p[1] + a[4 * r + 2] * p[2] + a[4 * r + 3]; } else copy(p, p + 3, o);
    }
    rtcCommitGeometry(g); rtcAttachGeometry(m.sc, g); rtcReleaseGeometry(g);
  }
  rtcCommitScene(m.sc); return m;
}
// recorre un rayo por dos escenas; devuelve la pieza opaca donde termina y marca las transparentes que cruza. -1 = salió
template <class F> int sigue(const Mundo& a, const Mundo& b, const float* o, const float* d, F marca) {
  float t0 = 1e-4f;
  for (int paso = 0; paso < 24; paso++) {
    int m = -1; float t = 1e30f;
    for (const Mundo* w : {&a, &b}) {
      RTCRayHit r; r.ray.org_x = o[0]; r.ray.org_y = o[1]; r.ray.org_z = o[2]; r.ray.dir_x = d[0]; r.ray.dir_y = d[1]; r.ray.dir_z = d[2]; r.ray.tnear = t0; r.ray.tfar = t; r.ray.mask = -1; r.ray.flags = 0; r.ray.time = 0; r.hit.geomID = r.hit.primID = RTC_INVALID_GEOMETRY_ID; r.hit.instID[0] = RTC_INVALID_GEOMETRY_ID;
      rtcIntersect1(w->sc, &r); if (r.hit.geomID != RTC_INVALID_GEOMETRY_ID) { t = r.ray.tfar; m = w->t[r.hit.primID]; }
    }
    if (m < 0) return -1; marca(PT[m]); if (!CL[m]) return PT[m]; t0 = t + 1e-4f;
  }
  return -2;
}

int main(int argc, char** argv) {
  FILE* f = fopen(argv[1], "rb"); int cab[5]; if (!f || fread(cab, 4, 5, f) != 5) return 1; nV = cab[0]; nT = cab[1]; nP = cab[2]; nN = cab[3]; nC = cab[4];
  lee(f, V, 3 * (size_t)nV); lee(f, T, 3 * (size_t)nT); lee(f, PT, nT); lee(f, NT, nT); lee(f, CL, nT); lee(f, M, 16 * (size_t)nN); lee(f, RQ, nN); lee(f, B, 6 * (size_t)nN); lee(f, C, nC + 1); lee(f, O, 4 * (size_t)C[nC]); fclose(f);
  const long R = atol(argv[3]), Rn = atol(argv[4]); dev = rtcNewDevice(nullptr);
  vector<int> fijos, moviles; for (int i = 0; i < nT; i++) (NT[i] < 0 ? fijos : moviles).push_back(i);
  vector<uint8_t> nada(nN, 0), todo(nN, 1); Mundo F = arma(fijos, nada, RTC_BUILD_QUALITY_MEDIUM), I = arma(moviles, nada, RTC_BUILD_QUALITY_MEDIUM), A = arma(moviles, todo, RTC_BUILD_QUALITY_MEDIUM);
  const int by = (nP + 8) / 8; vector<uint8_t> ve((size_t)nC * by, 0), ini(nP, 0);   // el último bit de cada fila: desde ahí se ve la calle
#pragma omp parallel
  { vector<uint8_t> z(nP, 0);
#pragma omp for schedule(dynamic, 4)
    for (int c = 0; c < nC; c++) { Azar a(c + 1); uint8_t* fila = &ve[(size_t)c * by]; for (int e = 0; e < 2; e++) for (long r = 0; r < R; r++) {
        const float* s0 = &O[4 * (C[c] + min(C[c + 1] - C[c] - 1, int(a.f() * (C[c + 1] - C[c]))))]; float o[3] = {s0[0] + (a.f() - .5f) * .05f, s0[2] + (s0[3] - s0[2]) * a.f(), s0[1] + (a.f() - .5f) * .05f}, y = 1 - 2 * a.f(), s = sqrtf(max(0.f, 1 - y * y)), g = 6.2831853f * a.f(), d[3] = {s * cosf(g), y, s * sinf(g)};
        int h = sigue(F, e ? A : I, o, d, [&](int p) { fila[p >> 3] |= 1 << (p & 7); if (!e) z[p] = 1; }); if (h == -1) fila[nP >> 3] |= 1 << (nP & 7); } }
#pragma omp critical
    for (int p = 0; p < nP; p++) ini[p] |= z[p]; }
  // lo que aparece al abrir cada parte móvil
  vector<vector<uint8_t>> rev(nN);
  for (int n = 0; n < nN; n++) {
    vector<uint8_t> e(nN, 0); for (int k = n, i = 0; k >= 0 && i < 8; k = RQ[k], i++) e[k] = 1; rev[n].assign(nP, 0); const float* b = &B[6 * n]; vector<int> cer; for (int i = 0; i < C[nC]; i++) { const float* s0 = &O[4 * i]; float dx = max(max(b[0] - s0[0], s0[0] - b[3]), 0.f), dz = max(max(b[2] - s0[1], s0[1] - b[5]), 0.f); if (dx * dx + dz * dz < 5.f) cer.push_back(i); } if (cer.empty()) continue; Mundo W = arma(moviles, e, RTC_BUILD_QUALITY_LOW);
#pragma omp parallel
    { vector<uint8_t> z(nP, 0);
#pragma omp for
      for (int h = 0; h < 64; h++) { Azar a(1000003ull * (n + 1) + h); for (long r = 0; r < Rn / 64; r++) {
          float q[3], o[3], d[3], l = 0; for (int k = 0; k < 3; k++) q[k] = b[k] - .12f + (b[k + 3] - b[k] + .24f) * a.f();
          const float* s0 = &O[4 * cer[min((int)cer.size() - 1, int(a.f() * cer.size()))]]; o[0] = s0[0]; o[2] = s0[1]; o[1] = s0[2] + (s0[3] - s0[2]) * a.f(); for (int k = 0; k < 3; k++) { d[k] = q[k] - o[k]; l += d[k] * d[k]; } l = 1 / sqrtf(max(l, 1e-9f)); for (float& k : d) k *= l;
          sigue(F, W, o, d, [&](int p) { z[p] = 1; }); } }
#pragma omp critical
      for (int p = 0; p < nP; p++) rev[n][p] |= z[p]; }
    rtcReleaseScene(W.sc);
  }
  f = fopen(argv[2], "wb"); fwrite(ve.data(), 1, ve.size(), f); fwrite(ini.data(), 1, nP, f); for (auto& r : rev) fwrite(r.data(), 1, nP, f); fclose(f);
  int s = 0; for (int p = 0; p < nP; p++) s += ini[p]; printf("  %d de %d piezas se ven con todo cerrado\n", s, nP); return 0;
}
