#include <algorithm>
#include <array>
#include <cassert>
#include <cstdlib>
#include <iostream>
#include <random>
#include <vector>
using namespace std;
using U = unsigned;
int dot(U a, U b) { return 24 - 2 * __builtin_popcount(a ^ b); }
const U M = (1 << 24) - 1;
U rot(U a) { return ((a & 07070707) << 3) | ((a & 070707070) >> 3); }
U J(U a) {
  U y = 0;
  // K_beta=-2(I+2J), row 0 -> 3, row 1 -> 2 with +, row 2 -> 1, row 3 -> 0 with
  // -
  for (int i = 0; i < 24; i++) {
    int f = i / 6, j = i % 6;
    int h = 6 * (3 - f) + (6 - j) % 6;
    y |= (((a >> h) & 1) ^ (f >= 2)) << i;
  }
  return y;
}
struct v {
  U x, r, j, jr;
};
vector<v> words;
mt19937 rng(82);
long long nodes = 0;
vector<int> chosen[2];
struct State {
  vector<int> f[2], p[2];
};
int trace[25];
bool rec(State &z, int k) {
  nodes++;
  trace[k]++;
  if (k == 24) {
    for (auto &r : chosen) {
      for (auto x : r) {
        auto u = words[x];
        cout << u.x << " ";
        if (u.r != (u.x ^ M))
          cout << u.r << " ";
      }
      cout << endl;
    }
    return true;
  }
  int t = k % 2, u = 1 - t;
  auto &A = k < 8 ? z.f[t] : z.p[t];
  for (int index = 0; index < (int)A.size(); index++) {
    int id = A[index];
    v w = words[id];
    State a;
    bool fail = 0;
    for (int typ = 0; typ < 2 && !fail; typ++)
      for (int who : {t, u}) {
        auto &out = typ ? a.p[who] : a.f[who];
        auto &in = typ ? z.p[who] : z.f[who];

        int nfixed = max(0, 4 - (int)chosen[who].size() - (who == t ? 1 : 0));
        int np = min(8, 12 - (int)chosen[who].size() - (who == t ? 1 : 0));
        int need = typ ? np : nfixed;
        if (!need)
          continue;
        int start = ((who == t) && typ == (k >= 8)) ? index + 1 : 0;
        out.reserve(in.size() / 4);
        for (int l = start; l < (int)in.size(); l++) {
          int q = in[l];
          auto &c = words[q];
          if (who == t) {
            if (dot(w.x, c.x) != 0 || (typ && k >= 8 && dot(w.r, c.x) != 0))
              continue;
          } else {
            int s = t ? 2 : -2;
            if (abs(dot(w.x, c.x) + s * dot(w.j, c.x)) != 12 ||
                (typ && k >= 8 &&
                 abs(dot(w.r, c.x) + s * dot(w.jr, c.x)) != 12))
              continue;
          }
          out.push_back(q);
        }
        if (out.size() < need) {
          fail = true;
          break;
        }
      }
    if (fail)
      continue;
    chosen[t].push_back(id);
    if (rec(a, k + 1))
      return true;
    chosen[t].pop_back();
    if (nodes > 80000)
      return false;
  }
  return false;
}
int main(int argc, char **argv) {
  rng.seed(argc > 1 ? atoi(argv[1]) : 2);
  State a;
  vector<int> b;
  for (int i = 0; i < 64; i++)
    if (__builtin_popcount(i) == 3)
      b.push_back(i);
  for (U u : b)
    for (U v : b)
      for (U w : b)
        for (U z : b) {
          U x = (u << 18) | (v << 12) | (w << 6) | z;
          if (x > M / 2)
            continue;
          U r = rot(x);
          assert(rot(r) == x && J(J(x)) == (x ^ M) && J(r) == rot(J(x)));
          if (x == (r ^ M))
            a.f[0].push_back(words.size());
          else if (x <= min(r, r ^ M) && !dot(x, r))
            a.p[0].push_back(words.size());
          else
            continue;
          words.push_back({x, r, J(x), J(r)});
        }
  a.f[1] = a.f[0];
  a.p[1] = a.p[0];
  cerr << a.f[0].size() << " " << a.p[0].size() << endl;
  for (int i = 0; i < 40; i++) {
    for (auto &s : a.f)
      shuffle(s.begin(), s.end(), rng);
    for (auto &s : a.p)
      shuffle(s.begin(), s.end(), rng);
    nodes = 0;
    fill(trace, trace + 25, 0);
    if (rec(a, 0))
      return 0;
    cerr << nodes;
    for (int x : trace)
      cerr << " " << x;
    cerr << endl;
  }
  return 1;
}
