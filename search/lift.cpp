#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <map>
#include <vector>
#ifdef NDEBUG
#error This checker requires assertions.
#endif
using namespace std;
using vec = array<int, 5>;
using ll = uint64_t;
int z[13] = {0, 1, 2, 1, 3, 2, 2, 4, 4, 1, 3, 4, 3};
int corr(vec a, vec b, int s) {
  int x = 0;
  for (int j = 0; j < 13; j++)
    x += a[z[j]] * b[z[(j + s) % 13]];
  return x;
}
int sum(vec v) { return 3 * (v[1] + v[2] + v[3] + v[4]) + v[0]; }
ll hashv(vec a) {
  ll h = 0;
  for (int i : a)
    h = h * 0x97e15bb5f8911c99ULL + i;
  return h;
}
struct ent {
  vec v;
  ll h;
  int n;
  int id;
  vec coeff;
};
map<int, vector<ent>> B[4];
vec D[4], N[4][2], R;
int K;
void rec(int i, vec v = {}, int k = 0) {
  if (k < 5) {
    int n = N[i][0][k] + N[i][1][k];
    for (int j = -n; j <= n; j += 2) {
      v[k] = j;
      rec(i, v, k + 1);
    }
    return;
  }
  if (sum(v) * sum(v) > K)
    return;
  vec a;
  for (int s = 0; s <= 2; s++)
    a[s] = corr(v, v, s);
  for (int s = 1; s <= 2; s++)
    a[2 + s] = corr(D[i], v, s) - corr(v, D[i], s);
  if (a[0] <= R[0])
    B[i][sum(v)].push_back({v, hashv(a), a[0], i, a});
}
ll cnt = 0, total = 0;
int t[4];
using mat = array<vec, 4>;
namespace lift {
using W = array<array<vec, 6>, 4>;
W d, supp, C;
ll rnd[10], sym[4][6][5], anti[4][6][5];
struct pos {
  int i, j, k;
};
ll nso, nao, solutions, reflected;

// Compute the linear tests for opposite j shifts.
void init(vec L[4][6]) {
  ll state = 4182;
  for (auto &x : rnd) {
    state ^= state << 13;
    state ^= state >> 7;
    state ^= state << 17;
    x = state;
  }
  for (int i = 0; i < 4; i++)
    for (int j = 0; j < 6; j++)
      for (int k = 0; k < 5; k++) {
        int x = L[i][j][k];
        assert(x == L[i][(6 - j) % 6][k]);
        supp[i][j][k] = abs(x) == 1;
        d[i][j][k] = abs(x) == 1 ? x : (abs(x) == 9 ? (x > 0 ? -2 : 2) : 0);
      }
  for (int i = 0; i < 4; i++)
    for (int j = 0; j < 6; j++)
      for (int k = 0; k < 5; k++) {
        auto G = [&](int h, int q) {
          int a = 0;
          for (int u = 0; u < 13; u++)
            if (z[u] == k)
              a += d[i][(j + 6 - h) % 6][z[(13 + u - q) % 13]] -
                   d[i][(j + h) % 6][z[(u + q) % 13]];
          return a;
        };
        for (int h = 1; h <= 2; h++)
          for (int q = 1; q <= 2; q++)
            sym[i][j][k] += rnd[2 * h + q - 3] * (G(h, q) + G(6 - h, q));
        for (int h = 1; h <= 2; h++)
          for (int q = 0; q <= 2; q++)
            anti[i][j][k] += rnd[4 + 3 * (h - 1) + q] * (G(h, q) - G(6 - h, q));
      }
}
// Binary subset sums. Store the first half and stream the second in Gray order.
struct Table {
  ll val[1 << 20];
  int prev[1 << 20], ht[1 << 16] = {};
  template <class F> void search(ll *u, int n, ll offset, F f) {
    int m = n / 2;
    assert(n <= 40);
    int lim = 1 << m;
    val[0] = offset;
    for (int x = 0; x < lim; x++) {
      if (x)
        val[x] = val[x & (x - 1)] + u[__builtin_ctz(x)];
      int k = val[x] >> 48;
      prev[x] = ht[k];
      ht[k] = x + 1;
    }
    ll h = 0;
    for (int x = 0; x < (1 << (n - m)); x++) {
      if (x) {
        int l = __builtin_ctz(x);
        h += ((x >> (l + 1)) & 1) ? u[m + l] : -u[m + l];
      }
      for (int p = ht[h >> 48] - 1; p >= 0; p = prev[p] - 1)
        if (h == val[p])
          f(ll(p) | (ll(x ^ (x >> 1)) << m));
    }
    for (int x = 0; x < lim; x++)
      ht[val[x] >> 48] = 0;
  }
} tb[2];
// Check the surviving orientations and all primitive character conditions.

void validate() {
  int error[6][3];
  bool re = true;
  for (int i = 0; i < 4; i++)
    for (int j = 0; j < 6; j++)
      for (int k = 0; k < 5; k++) {
        assert(abs(C[i][j][k]) == supp[i][j][k]);
        if (C[i][j][k] != C[i][(6 - j) % 6][k])
          re = false;
      }
  reflected += re;
  for (int h = 0; h < 6; h++)
    for (int q = 0; q < 3; q++) {
      int E = 0, O = 0;
      for (int i = 0; i < 4; i++)
        for (int j = 0; j < 6; j++) {
          auto &a = d[i][j], &b = d[i][(j + h) % 6], &u = C[i][j],
               &v = C[i][(j + h) % 6];
          E += corr(a, b, q) + 11 * corr(u, v, q);
          O += corr(a, v, q) - corr(u, b, q);
        }
      assert(!O);
      error[h][q] = E - 3452 * (!h && !q);
    }
  bool exact = true;
  for (auto &row : error)
    for (int x : row)
      if (x != 0)
        exact = false;
  if (exact) {
    solutions++;
    cout << "\nSOLUTION";
    for (auto &r : C)
      for (auto &v : r)
        for (int x : v)
          cout << " " << x;
    cout << endl;
  }
}
// When each row of D is constant at odd j, O at even shifts depends only
// on the even half of the centered C. Odd shifts see only the odd half.
// Each stored row has three sites per z-class. Half sums are fixed.
struct Piece {
  array<array<vec, 3>, 4> c;
  int a, b;
};
vector<Piece> halves[2];
ll pairs = 0, diag = 0, center = 0;
int goals[2], goals3[3];
void targets() {
  for (auto &r : d)
    assert(r[1] == r[3] && r[1] == r[5]);
  for (int q = 0; q <= 2; q++) {
    int a = 0, b = 0;
    for (auto &r : d)
      for (int j = 0; j < 6; j++) {
        a += corr(r[j], r[j], q);
        b += corr(r[j], r[(j + 3) % 6], q);
      }
    assert(a % 11 == (q ? 0 : 3452 % 11) && b % 11 == 0);
    if (q)
      goals[q - 1] = -a / 11;
    goals3[q] = -b / 11;
  }
}
void save(int parity) {
  Piece v = {};
  for (int i = 0; i < 4; i++)
    for (int j = 0; j < 3; j++) {
      auto &c = v.c[i][j] = C[i][2 * j + parity];
      v.a += corr(c, c, 1);
      v.b += corr(c, c, 2);
    }
  halves[parity].push_back(v);
}
void join() {
  pairs += ll(halves[0].size()) * halves[1].size();
  for (auto &a : halves[0])
    for (auto &b : halves[1]) {
      if (a.a + b.a != goals[0] || a.b + b.b != goals[1])
        continue;
      diag++;
      bool ok = true;
      for (int q = 0; q <= 2; q++) {
        int x = 0;
        for (int i = 0; i < 4; i++)
          for (int j = 0; j < 3; j++) {
            auto &s = a.c[i][j], &t = b.c[i][(j + 1) % 3];
            x += corr(s, t, q) + corr(t, s, q);
          }
        if (x != goals3[q]) {
          ok = false;
          break;
        }
      }
      if (!ok)
        continue;
      center++;
      for (int i = 0; i < 4; i++)
        for (int j = 0; j < 3; j++) {
          C[i][2 * j] = a.c[i][j];
          C[i][2 * j + 1] = b.c[i][j];
        }
      validate();
    }
}
// First choose which reflected pairs disagree. Then orient these pairs.
void part(mat &plus, mat &minus, int parity) {
  halves[parity].clear();
  ll off = 0, dx[40], dy[40];
  int n = 0, m = 0;
  pos X[40], Y[40];
  C = {};
  for (int i = 0; i < 4; i++)
    for (int j = parity ? 1 : 2; j <= 2; j += 2)
      for (int k = 0; k < 5; k++) {
        int r = j == 1 ? 3 : 0;
        int v = (plus[i][k] + (j == 1 ? -1 : 1) * minus[i][k]) / 2;
        int p = supp[i][j][k];
        // Multiply C by 3, then subtract the sum over its parity.
        // The real character equations make this equivalent for O.
        off -= v * (sym[i][j][k] + sym[i][6 - j][k] + sym[i][r][k]);
        if (p && v == 0) {
          Y[m++] = {i, j, k};
          continue;
        }
        int w = p ? (v < 0 ? -1 : 1) : 0;
        C[i][j][k] = C[i][6 - j][k] = w;
        C[i][r][k] = v - 2 * w;
        auto &A = sym[i];
        off += 3 * (w * (A[j][k] + A[6 - j][k]) + (v - 2 * w) * A[r][k]);
        if (p && abs(v) == 1) {
          dx[n] = 3 * w * (2 * A[r][k] - A[j][k] - A[6 - j][k]);
          X[n++] = {i, j, k};
        }
      }
  tb[0].search(dx, n, off, [&](ll mask) {
    nso++;
    int a = m;
    for (ll w = mask; w; w &= w - 1)
      Y[a++] = X[__builtin_ctzll(w)];
    ll base = 0;
    for (int t = 0; t < a; t++) {
      auto [i, j, k] = Y[t];
      auto &A = anti[i];
      ll v = A[j][k] - A[6 - j][k];
      base += v;
      dy[t] = -2 * v;
    }
    tb[1].search(dy, a, base, [&](ll signs) {
      nao++;
      W old = C;
      for (int t = 0; t < a; t++) {
        auto [i, j, k] = Y[t];
        int r = j == 1 ? 3 : 0;
        C[i][r][k] += 2 * C[i][j][k];
        C[i][j][k] = 1 - 2 * int((signs >> t) & 1);
        C[i][6 - j][k] = -C[i][j][k];
      }
      save(parity);
      C = old;
    });
  });
}

void run(mat &plus, mat &minus) {
  part(plus, minus, 0);
  if (halves[0].empty())
    return;
  part(plus, minus, 1);
  join();
}
} // namespace lift

map<int, vector<mat>> Plus;
int b;
ll joins;
// Match the two character solutions modulo 4 and impose magnitude bounds.
void hit(ent &x, ent &y, ent &r, ent &s) {
  mat a;
  for (int k = 0; k < 5; k++)
    if (x.coeff[k] + y.coeff[k] + r.coeff[k] + s.coeff[k] != R[k])
      return;
  for (auto e : {x, y, r, s})
    a[e.id] = e.v;
  int key = 0;
  for (int i = 0; i < 4; i++)
    for (int k = 0; k < 5; k++)
      key = key * 2 + (((a[i][k] + 12 - 2 * b * N[i][1][k]) & 2) >> 1);
  if (!b)
    Plus[key].push_back(a);
  else if (Plus.count(key))
    for (auto &c : Plus.at(key)) {
      bool ok = true;
      for (int i = 0; i < 4 && ok; i++)
        for (int k = 0; k < 5; k++) {
          int even = c[i][k] + a[i][k], odd = c[i][k] - a[i][k];
          assert((even - 2 * N[i][0][k]) % 4 == 0 &&
                 (odd - 2 * N[i][1][k]) % 4 == 0);
          if (abs(even) > 2 * N[i][0][k] || abs(odd) > 2 * N[i][1][k])
            ok = false;
        }
      if (ok) {
        joins++;
        lift::run(c, a);
      }
    }
  total++;
}

// Enumerate feasible norm decompositions, then match two pairs of blocks.
void solve(int d, int norm) {
  if (d < 4) {
    for (auto &kv : B[d]) {
      int x = kv.first;
      if (x * x <= norm) {
        t[d] = x;
        solve(d + 1, norm - x * x);
      }
    }
    return;
  }
  if (norm)
    return;
  vector<ent> *a[4];
  for (int i = 0; i < 4; i++)
    a[i] = &B[i][t[i]];
  sort(a, a + 4, [](auto x, auto y) { return x->size() < y->size(); });
  cnt += a[0]->size() * a[3]->size() + a[1]->size() * a[2]->size();

  ll target = hashv(R);
  static int ht[1 << 20];
  static int nxt[1 << 21];
  static ll val[1 << 21];
  int n = 0;
  static ent *l[1 << 21], *m[1 << 21];
  for (auto &x : *a[0])
    for (auto &y : *a[3]) {
      ll v = x.h + y.h;
      int key = v >> 44;
      assert(n + 1 < (1 << 21));
      val[++n] = v;
      l[n] = &x;
      m[n] = &y;
      nxt[n] = ht[key];
      ht[key] = n;
    }
  for (auto &x : *a[1])
    for (auto &y : *a[2]) {
      ll v = target - x.h - y.h;
      for (int p = ht[v >> 44]; p; p = nxt[p])
        if (val[p] == v)
          hit(*l[p], *m[p], x, y);
    }
  for (int i = 1; i <= n; i++)
    ht[val[i] >> 44] = 0;
}
int main() {

  vec L[4][6];
  for (auto &r : L)
    for (auto &v : r)
      for (int &x : v) {
        cin >> x;
        assert(cin && (abs(x) == 1 || abs(x) == 9 || abs(x) == 11));
      }
  for (int h = 0; h < 6; h++)
    for (int q = 0; q < 13; q++) {
      int a = 0;
      for (auto &r : L)
        for (int j = 0; j < 6; j++)
          a += corr(r[j], r[(j + h) % 6], q);
      assert(a == (h ? 44 : (q ? -220 : 3232)));
    }
  lift::init(L);
  lift::targets();
  for (b = 0; b < 2; b++) {
    R = {3452};
    K = 3452;
    for (int i = 0; i < 4; i++) {
      D[i] = {};
      N[i][0] = N[i][1] = {};
      B[i].clear();
      for (int j = 0; j < 6; j++)
        for (int k = 0; k < 5; k++) {
          int x = L[i][j][k];
          N[i][j % 2][k] += abs(x) == 1;
          D[i][k] += (b && j % 2 ? -1 : 1) *
                     (abs(x) == 1 ? x : (abs(x) == 9 ? (x > 0 ? -2 : 2) : 0));
        }
      for (int s = 0; s < 3; s++)
        R[s] -= corr(D[i], D[i], s);
      K -= sum(D[i]) * sum(D[i]);
    }
    for (int s = 0; s < 3; s++) {
      assert(R[s] % 11 == 0);
      R[s] /= 11;
    }
    assert(K % 11 == 0);
    K /= 11;
    cout << b << " " << K << " " << R[0] << " " << R[1] << " " << R[2] << endl;
    cnt = total = 0;
    for (int i = 0; i < 4; i++) {
      rec(i);
      int h = 0;
      for (auto &kv : B[i])
        h += kv.second.size();
      cout << h << " ";
    }
    cout << endl;
    solve(0, K);
    cout << cnt << " " << total << " joined " << joins << endl;
  }

  cout << "\ncounts " << lift::pairs << " " << lift::diag << " " << lift::center
       << " " << lift::solutions << endl;
}
