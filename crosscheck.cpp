// Independent enumeration: intersect sets of possible last landmarks.
// Uses the analytic distance, unlike verify.py (which runs BFS).
// Compile with g++ -std=c++17 -O3 crosscheck.cpp -o crosscheck
#include <algorithm>
#include <array>
#include <bitset>
#include <cstdint>
#include <iostream>
#include <utility>
#include <vector>
using namespace std;
constexpr int limit = 360;
using Bits = bitset<limit>;
int main() {
    cout << "n,rooted_three,rooted_four\n";
    for (int n=7; n<=limit; ++n) {
        vector<vector<int>> d(n, vector<int>(n));
        for (int u=0; u<n; ++u) for (int v=0; v<n; ++v) {
            int s = max(u,v)-min(u,v);
            s = min(s,n-s);
            d[u][v] = s==1 ? 2 : (s+2)/3;
        }
        // Each constraint lists all vertices capable of separating one pair.
        vector<Bits> cuts;
        for (int u=0; u<n; ++u) for (int v=0; v<u; ++v) {
            if (d[u][0]!=d[v][0]) continue;
            Bits cut;
            for (int w=1; w<n; ++w) if (d[u][w]!=d[v][w]) cut.set(w);
            cuts.push_back(cut);
        }
        vector<Bits> suffix(n);
        for (int j=n-2; j>=0; --j) {
            suffix[j] = suffix[j+1];
            suffix[j].set(j+1);
        }
        int64_t threes=0, fours=0;
        for (int i=1; i<n-1; ++i) {
            vector<Bits> left;
            for (const auto &cut:cuts) if (!cut[i]) left.push_back(cut);
            for (int j=i+1; j<n; ++j) {
                Bits candidates = suffix[j];
                bool resolved = true;
                for (const auto &cut:left) if (!cut[j]) {
                    resolved = false;
                    candidates &= cut;
                    if (candidates.none()) break;
                }
                threes += resolved;
                fours += candidates.count();
            }
        }
        cout << n << ',' << threes << ',' << fours << '\n';
    }
}
