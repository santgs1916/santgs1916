// Empaca islas 2D (en metros) en un mapa cuadrado, por primer hueco libre y con forma real.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <numeric>
#include <vector>
using namespace std;
typedef uint64_t u64;

struct Isla { int W, H; bool rect; vector<vector<pair<int, int>>> filas; };

struct Mapa {
  int n, w; vector<u64> b;
  Mapa(int n) : n(n), w((n + 63) / 64), b((size_t)n * ((n + 63) / 64), 0) {}
  // último bit ocupado en [a,b] de la fila y, o -1
  inline int ultimo(int y, int a, int c) const {
    const u64* r = &b[(size_t)y * w];
    int i = c >> 6, j = a >> 6;
    u64 m = r[i] & (~0ull >> (63 - (c & 63)));
    while (true) {
      if (i == j) m &= ~0ull << (a & 63);
      if (m) return (i << 6) + 63 - __builtin_clzll(m);
      if (i == j) return -1;
      m = r[--i];
    }
  }
  inline void llenar(int y, int a, int c) {
    if (y < 0 || y >= n) return;
    a = max(a, 0); c = min(c, n - 1);
    if (a > c) return;
    u64* r = &b[(size_t)y * w];
    for (int i = a >> 6; i <= c >> 6; i++) {
      u64 m = ~0ull;
      if (i == a >> 6) m &= ~0ull << (a & 63);
      if (i == c >> 6) m &= ~0ull >> (63 - (c & 63));
      r[i] |= m;
    }
  }
};

static float dist2seg(float px, float py, float ax, float ay, float bx, float by) {
  float dx = bx - ax, dy = by - ay, l = dx * dx + dy * dy;
  float t = l > 1e-12f ? max(0.f, min(1.f, ((px - ax) * dx + (py - ay) * dy) / l)) : 0;
  float x = ax + t * dx - px, y = ay + t * dy - py;
  return x * x + y * y;
}

// toff: inicio de triángulos por isla (n+1); tri: 6 floats por triángulo en metros, con mínimo en 0.
// dim: 2 floats por isla. sal: ox, oy, escala u, escala v por isla; rot: 1 si se giró 90°.
extern "C" int empacar(int n, const int* toff, const float* tri, const float* dim, const uint8_t* rect, float tpu, int pad, int tam, float* sal, uint8_t* rot, const int* fijo) {
  vector<Isla> is(n);
  vector<float> esc(2 * n);
  for (int k = 0; k < n; k++) {
    float dx = dim[2 * k], dy = dim[2 * k + 1];
    int a, b;
    if (fijo[k]) { a = b = fijo[k] - 1; }
    else {
      a = (int)lround(dx * tpu); b = (int)lround(dy * tpu);
      if (a == 0 && dx * tpu > .3f) a = 1;
      if (b == 0 && dy * tpu > .3f) b = 1;
    }
    rot[k] = b > a;
    esc[2 * k] = dx > 1e-9f ? a / dx : 0; esc[2 * k + 1] = dy > 1e-9f ? b / dy : 0;
    if (rot[k]) swap(a, b);
    Isla& I = is[k];
    I.W = a + 1; I.H = b + 1; I.rect = rect[k];
    if (I.W + 2 > tam || I.H + 2 > tam) return -1;
    if (!I.rect) {
      vector<vector<uint8_t>> g(I.H, vector<uint8_t>(I.W, 0));
      for (int t = toff[k]; t < toff[k + 1]; t++) {
        float p[6];
        for (int i = 0; i < 3; i++) {
          float u = tri[6 * t + 2 * i] * esc[2 * k], v = tri[6 * t + 2 * i + 1] * esc[2 * k + 1];
          p[2 * i] = rot[k] ? v : u; p[2 * i + 1] = rot[k] ? u : v;
        }
        int x0 = max(0, (int)floor(min({p[0], p[2], p[4]}) - 1)), x1 = min(I.W - 1, (int)ceil(max({p[0], p[2], p[4]}) + 1));
        int y0 = max(0, (int)floor(min({p[1], p[3], p[5]}) - 1)), y1 = min(I.H - 1, (int)ceil(max({p[1], p[3], p[5]}) + 1));
        float s = (p[2] - p[0]) * (p[5] - p[1]) - (p[3] - p[1]) * (p[4] - p[0]);
        for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) if (!g[y][x]) {
          bool d = true;
          for (int i = 0; i < 3 && d; i++) {
            int j = (i + 1) % 3;
            float e = (p[2 * j] - p[2 * i]) * (y - p[2 * i + 1]) - (p[2 * j + 1] - p[2 * i + 1]) * (x - p[2 * i]);
            if (e * s < 0) d = false;
          }
          if (!d) for (int i = 0; i < 3 && !d; i++) { int j = (i + 1) % 3; if (dist2seg(x, y, p[2 * i], p[2 * i + 1], p[2 * j], p[2 * j + 1]) < 1.02f) d = true; }
          if (d) g[y][x] = 1;
        }
      }
      I.filas.resize(I.H);
      for (int y = 0; y < I.H; y++) for (int x = 0; x < I.W;) {
        if (!g[y][x]) { x++; continue; }
        int a = x; while (x < I.W && g[y][x]) x++;
        I.filas[y].push_back({a, x - 1});
      }
    } else I.filas.assign(I.H, {{0, I.W - 1}});
  }
  vector<int> o(n); iota(o.begin(), o.end(), 0);
  sort(o.begin(), o.end(), [&](int a, int b) {
    const Isla &A = is[a], &B = is[b];
    bool ga = !A.rect && (long)A.W * A.H > 6000, gb = !B.rect && (long)B.W * B.H > 6000;
    if (ga != gb) return ga;
    if (ga) return (long)A.W * A.H > (long)B.W * B.H;
    if (A.H != B.H) return A.H > B.H;
    if (A.W != B.W) return A.W > B.W;
    return a < b;
  });
  Mapa M(tam);
  int malos = 0, py = 0, ph = -1, pw = -1;
  for (int k : o) {
    Isla& I = is[k];
    int y = (I.H == ph && I.W == pw) ? py : 0;
    bool ok = false; int X = 0;
    for (; y + I.H <= tam && !ok; y++) {
      int x = 0;
      while (x + I.W <= tam) {
        int salto = 0;
        for (int r = 0; r < I.H && !salto; r++) for (auto& s : I.filas[r]) {
          int q = M.ultimo(y + r, x + s.first, x + s.second);
          if (q >= 0) { salto = q - (x + s.first) + 1; break; }
        }
        if (!salto) { ok = true; X = x; break; }
        x += salto;
      }
      if (ok) break;
    }
    if (!ok) { malos++; return malos; }
    py = y; ph = I.H; pw = I.W;
    for (int r = 0; r < I.H; r++) for (auto& s : I.filas[r]) for (int d = -pad; d <= pad; d++) M.llenar(y + r + d, X + s.first - pad, X + s.second + pad);
    sal[4 * k] = X; sal[4 * k + 1] = y; sal[4 * k + 2] = esc[2 * k]; sal[4 * k + 3] = esc[2 * k + 1];
  }
  return 0;
}
