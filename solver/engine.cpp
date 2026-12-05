// Normal-mode Wordle. The table stores one byte per (legal guess, hidden answer).
// Build with c++ -O3 -std=c++17 solver/engine.cpp -o wordle-engine.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <sstream>
#include <stdexcept>
#include <string>
#include <tuple>
#include <utility>
#include <vector>

using Words = std::vector<std::string>;
using State = std::vector<int>;
constexpr int patterns = 243;
constexpr int win = 242;

Words read_words(const char* filename) {
    std::ifstream input(filename);
    if (!input) throw std::runtime_error(std::string("Cannot open ") + filename);
    Words words;
    for (std::string s; input >> s;) {
        for (char& c : s) {
            if (c >= 'a' && c <= 'z') c -= 'a' - 'A';
        }
        if (s.size() != 5 || s.find_first_not_of("ABCDEFGHIJKLMNOPQRSTUVWXYZ") != std::string::npos)
            throw std::runtime_error("Invalid word: " + s);
        words.push_back(s);
    }
    std::sort(words.begin(), words.end());
    if (words.empty() || std::adjacent_find(words.begin(), words.end()) != words.end())
        throw std::runtime_error("Expected a nonempty, distinct word list.");
    return words;
}

int feedback(const std::string& guess, const std::string& answer) {
    std::array<int, 26> remaining{};
    std::array<int, 5> tiles{};
    for (int i = 0; i < 5; ++i) {
        if (guess[i] == answer[i]) tiles[i] = 2;
        else ++remaining[answer[i] - 'A'];
    }
    int code = 0;
    for (int i = 0; i < 5; ++i) {
        int& copies = remaining[guess[i] - 'A'];
        if (tiles[i] == 0 && copies > 0) {
            tiles[i] = 1;
            --copies;
        }
        code = 3 * code + tiles[i];
    }
    return code;
}

class Game {
public:
    Words guesses, answers;
    State all, answer_guess;
    std::vector<std::uint8_t> table;

    Game(Words allowed, Words hidden) : guesses(std::move(allowed)), answers(std::move(hidden)),
        all(answers.size()), table(guesses.size() * answers.size()) {
        std::iota(all.begin(), all.end(), 0);
        for (const auto& answer : answers) {
            auto it = std::lower_bound(guesses.begin(), guesses.end(), answer);
            if (it == guesses.end() || *it != answer)
                throw std::runtime_error("Answer is not a legal guess: " + answer);
            answer_guess.push_back(int(it - guesses.begin()));
        }
        for (size_t g = 0; g < guesses.size(); ++g)
            for (size_t a = 0; a < answers.size(); ++a)
                table[g * answers.size() + a] = feedback(guesses[g], answers[a]);
    }

    const std::uint8_t* row(int g) const { return table.data() + g * answers.size(); }

    // The winning response terminates immediately. All other responses cost another turn.
    std::vector<State> branches(const State& state, int guess) const {
        std::array<State, patterns> buckets;
        auto clues = row(guess);
        for (int a : state) if (clues[a] != win) buckets[clues[a]].push_back(a);
        std::vector<State> groups;
        for (auto& bucket : buckets) if (!bucket.empty()) groups.push_back(std::move(bucket));
        std::stable_sort(groups.begin(), groups.end(), [](const State& a, const State& b) {
            return a.size() > b.size();
        });
        return groups;
    }

    // With two turns we need a single guess giving each possible answer a different response.
    int separator(const State& state, bool prefer_familiar = false) const {
        if (state.size() > patterns) return -1;
        std::array<int, patterns> seen{};
        int stamp = 0;
        auto separates = [&](int guess) {
            ++stamp;
            auto clues = row(guess);
            for (int a : state) {
                int p = clues[a];
                if (seen[p] == stamp) return false;
                seen[p] = stamp;
            }
            return true;
        };
        for (int a : state) if (separates(answer_guess[a])) return answer_guess[a];
        if (prefer_familiar)
            for (int g : answer_guess) if (separates(g)) return g;
        for (int g = 0; g < int(guesses.size()); ++g) if (separates(g)) return g;
        return -1;
    }

    // Inside a branch, try familiar answer-list words first, then rank by expected
    // remaining candidates. These preferences only order a complete search.
    State guess_order(const State& state) const {
        using Rank = std::tuple<bool, long long, bool, int>;
        std::vector<Rank> ranks;
        for (int g = 0; g < int(guesses.size()); ++g) {
            std::array<int, patterns> counts{};
            auto clues = row(g);
            long long squares = 0;
            for (int a : state) squares += 2 * counts[clues[a]]++ + 1;
            if (state.size() > 1 && squares == static_cast<long long>(state.size()) * static_cast<long long>(state.size()))
                continue;  // This guess leaves exactly the same problem.
            bool rare_probe = state.size() < all.size() &&
                !std::binary_search(answer_guess.begin(), answer_guess.end(), g);
            ranks.emplace_back(rare_probe, squares, !counts[win], g);
        }
        std::sort(ranks.begin(), ranks.end());
        State order;
        for (const auto& entry : ranks) order.push_back(std::get<3>(entry));
        return order;
    }
};

class Policy {
    const Game& game;
    std::map<std::pair<int, State>, int> memo;
    int move(const State& state, int turns) {
        if (state.size() == 1) return game.answer_guess[state[0]];
        if (turns <= 1) return -1;
        auto key = std::make_pair(turns, state);
        auto it = memo.find(key);
        if (it != memo.end()) return it->second;
        int best = -1;
        if (turns == 2) best = game.separator(state, true);
        else {
            for (int g : game.guess_order(state)) {
                auto groups = game.branches(state, g);
                if (std::all_of(groups.begin(), groups.end(), [&](const State& child) {
                    return move(child, turns - 1) >= 0;
                })) {
                    best = g;
                    break;
                }
            }
        }
        memo.emplace(std::move(key), best);
        return best;
    }

    void write(const State& state, int horizon, int guess, const std::string& prefix) {
        auto line = prefix + game.guesses[guess];
        auto clues = game.row(guess);
        for (int a : state) if (clues[a] == win) std::cout << line << '\n';
        for (const auto& child : game.branches(state, guess)) {
            // Once inside a winning tree, spend the fewest turns possible on each branch.
            int next = -1, depth = 1;
            for (; depth < horizon; ++depth) {
                next = move(child, depth);
                if (next >= 0) break;
            }
            if (next < 0) throw std::logic_error("Missing winning continuation");
            write(child, depth, next, line + " ");
        }
    }

public:
    explicit Policy(const Game& g) : game(g) {}
    void recommend(int budget) {
        for (int depth = 1; depth <= budget; ++depth) {
            int g = move(game.all, depth);
            if (g >= 0) {
                std::cout << depth << ' ' << game.guesses[g] << '\n';
                return;
            }
        }
        std::cout << "0\n";  // No guaranteed win inside this horizon.
    }

    bool build(int horizon) {
        int first = move(game.all, horizon);
        if (first < 0) return false;
        write(game.all, horizon, first, "");
        return true;
    }
};

// A witness is a group that no legal guess can separate in a single row.
// Any first AND second guesses giving uniform feedback on that group leave
// an impossible two-turn endgame. A collection of such witnesses can rule
// out four turns without storing billions of pairs of first/second guesses.
class FourTurnProof {
    using Mask = std::vector<std::uint64_t>;
    struct Witness { State words; Mask splitting_guesses; };
    const Game& game;
    std::vector<Witness> witnesses;
    Mask full;

    static bool intersect(Mask& remaining, const Mask& allowed) {
        std::uint64_t any = 0;
        for (size_t i = 0; i < remaining.size(); ++i) {
            remaining[i] &= allowed[i];
            any |= remaining[i];
        }
        return any != 0;
    }

    int uniform(int guess, const State& words) const {
        auto row = game.row(guess);
        int first = row[words.front()];
        for (int word : words) if (row[word] != first) return -1;
        return first;
    }

    void remember(State words) {
        Mask splits(full.size());
        for (int g = 0; g < int(game.guesses.size()); ++g)
            if (uniform(g, words) < 0) splits[g / 64] |= std::uint64_t(1) << (g % 64);
        witnesses.push_back({std::move(words), std::move(splits)});
    }

    State shrink(State words) const {
        // Remove chunks first, then individual answers. Failure on a subset
        // implies failure on every superset under the same legal guesses.
        for (int chunk = int(words.size()) / 2; chunk >= 1; chunk /= 2) {
            for (int i = 0; i < int(words.size());) {
                int end = std::min(i + chunk, int(words.size()));
                State smaller(words);
                smaller.erase(smaller.begin() + i, smaller.begin() + end);
                if (smaller.size() > 2 && game.separator(smaller) < 0)
                    words = std::move(smaller);
                else i = end;
            }
        }
        return words;
    }

    bool feasible_in_three(const State& state) {
        if (state.size() <= 3) return true;
        Mask remaining = full;
        std::vector<bool> present(game.answers.size());
        for (int a : state) present[a] = true;
        for (const auto& witness : witnesses) {
            if (std::all_of(witness.words.begin(), witness.words.end(), [&](int a) { return present[a]; }))
                if (!intersect(remaining, witness.splitting_guesses)) return false;
        }
        for (int g = 0; g < int(game.guesses.size()); ++g) {
            if (!(remaining[g / 64] & (std::uint64_t(1) << (g % 64)))) continue;
            auto groups = game.branches(state, g);
            auto fail = std::find_if(groups.begin(), groups.end(), [&](const State& child) {
                return child.size() > 2 && game.separator(child) < 0;
            });
            if (fail == groups.end()) return true;
            remember(shrink(*fail));
            if (!intersect(remaining, witnesses.back().splitting_guesses)) return false;
        }
        return false;
    }

    int refuting_reply(int guess) const {
        // For each possible first reply track all second guesses still viable.
        std::array<Mask, patterns> possible;
        for (const auto& witness : witnesses) {
            int p = uniform(guess, witness.words);
            if (p < 0) continue;
            if (possible[p].empty()) possible[p] = full;
            if (!intersect(possible[p], witness.splitting_guesses)) return p;
        }
        return -1;
    }

public:
    explicit FourTurnProof(const Game& g) : game(g), full((g.guesses.size() + 63) / 64, ~std::uint64_t(0)) {
        if (g.guesses.size() % 64) full.back() = (std::uint64_t(1) << (g.guesses.size() % 64)) - 1;
    }

    void discover() {
        for (int g = 0; g < int(game.guesses.size()); ++g) {
            if (refuting_reply(g) < 0) {
                auto groups = game.branches(game.all, g);
                bool wins = std::all_of(groups.begin(), groups.end(), [&](const State& group) {
                    return feasible_in_three(group);
                });
                if (wins) throw std::runtime_error("Four turns suffice with " + game.guesses[g]);
                if (refuting_reply(g) < 0) throw std::logic_error("Incomplete refutation");
            }
            if ((g + 1) % 500 == 0)
                std::cerr << "Ruled out " << g + 1 << " openers using " << witnesses.size() << " witnesses\n";
        }
        // Keep witnesses that actually remove a possible second guess on a
        // refuting branch. Groups that collapse under many guesses go first.
        std::vector<std::pair<int, int>> order;
        for (int i = 0; i < int(witnesses.size()); ++i) {
            int splitting = 0;
            for (auto bits : witnesses[i].splitting_guesses)
                for (; bits; bits &= bits - 1) ++splitting;
            order.emplace_back(splitting, i);
        }
        std::sort(order.begin(), order.end());
        std::vector<Witness> ranked;
        for (auto entry : order) ranked.push_back(std::move(witnesses[entry.second]));
        witnesses.swap(ranked);
        std::vector<bool> used(witnesses.size());
        for (int g = 0; g < int(game.guesses.size()); ++g) {
            int p = refuting_reply(g);
            Mask remaining = full;
            for (size_t i = 0; i < witnesses.size(); ++i) {
                const auto& w = witnesses[i];
                if (uniform(g, w.words) != p) continue;
                bool changed = false, any = false;
                for (size_t j = 0; j < remaining.size(); ++j) {
                    auto next = remaining[j] & w.splitting_guesses[j];
                    changed |= next != remaining[j];
                    any |= next != 0;
                    remaining[j] = next;
                }
                if (changed) used[i] = true;
                if (!any) break;
            }
        }
        for (size_t i = 0; i < witnesses.size(); ++i) {
            if (!used[i]) continue;
            const auto& words = witnesses[i].words;
            for (size_t k = 0; k < words.size(); ++k)
                std::cout << (k ? " " : "") << game.answers[words[k]];
            std::cout << '\n';
        }
    }

    void verify(std::istream& input);
};

void FourTurnProof::verify(std::istream& input) {
    for (std::string line; std::getline(input, line);) {
        std::istringstream stream(line);
        State words;
        for (std::string word; stream >> word;) {
            auto it = std::lower_bound(game.answers.begin(), game.answers.end(), word);
            if (it == game.answers.end() || *it != word) throw std::runtime_error("Unknown witness answer: " + word);
            words.push_back(int(it - game.answers.begin()));
        }
        std::sort(words.begin(), words.end());
        if (words.size() < 3 || std::adjacent_find(words.begin(), words.end()) != words.end() ||
            game.separator(words) >= 0) throw std::runtime_error("Invalid two-turn witness");
        remember(std::move(words));
    }
    for (int g = 0; g < int(game.guesses.size()); ++g) {
        int p = refuting_reply(g);
        if (p < 0) throw std::runtime_error("Certificate does not cover opener " + game.guesses[g]);
        std::cout << game.guesses[g] << ' ' << p << '\n';
    }
    std::cerr << witnesses.size() << " witnesses exclude all " << game.guesses.size() << " four-turn openers\n";
}

int main(int argc, char** argv) {
    try {
        if (argc < 4) throw std::runtime_error("Usage: engine GUESSES ANSWERS (--tree TURNS | --next TURNS | --prove-four | --verify-four CERTIFICATE)");
        Game game(read_words(argv[1]), read_words(argv[2]));
        std::string command = argv[3];
        if ((command == "--tree" || command == "--next") && argc == 5) {
            int turns = std::stoi(argv[4]);
            if (turns < 1 || turns > 6) throw std::runtime_error("Use a horizon from 1 to 6.");
            if (command == "--next") Policy(game).recommend(turns);
            else if (!Policy(game).build(turns)) throw std::runtime_error("No strategy within the turn budget");
        } else if (command == "--prove-four" && argc == 4) FourTurnProof(game).discover();
        else if (command == "--verify-four" && argc == 5) {
            std::ifstream input(argv[4]);
            if (!input) throw std::runtime_error("Cannot open certificate file");
            FourTurnProof(game).verify(input);
        } else throw std::runtime_error("Unknown command or wrong number of arguments");
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
