import itertools
import random

from selfies.utils.matching_utils import find_perfect_matching


def _is_valid(graph, matching):
    return all(
        matching[i] is not None and matching[matching[i]] == i
        and matching[i] in graph[i]
        for i in range(len(graph))
    )


def _has_perfect_matching(graph):
    def rec(free):
        if not free:
            return True
        v = min(free)
        return any(rec(free - {v, u}) for u in graph[v] if u in free)

    return rec(frozenset(range(len(graph))))


def test_odd_cycle_graph():
    """Graph (acenaphthylene's delocalized subgraph) containing a 5-cycle,
    for which a plain BFS augmenting path search gives an invalid matching.
    """
    graph = [[2, 1], [6, 0], [5, 0, 3], [4, 2], [11, 3], [6, 2, 9],
             [1, 7, 5], [6, 8], [10, 7], [10, 5, 11], [9, 8], [9, 4]]
    matching = find_perfect_matching(graph)
    assert matching is not None and _is_valid(graph, matching)


def test_triangle_with_tail():
    # blossom (triangle 0-1-2) attached to path 2-3
    graph = [[1, 2], [0, 2], [0, 1, 3], [2]]
    matching = find_perfect_matching(graph)
    assert matching is not None and _is_valid(graph, matching)


def test_no_perfect_matching():
    assert find_perfect_matching([[1, 2], [0, 2], [0, 1]]) is None  # odd size
    assert find_perfect_matching([[1], [0], [], [4], [3]]) is None


def test_random_graphs_against_brute_force():
    random.seed(0)
    for _ in range(2000):
        n = random.choice([2, 4, 6, 8, 10])
        p = random.choice([0.15, 0.25, 0.4])
        graph = [[] for _ in range(n)]
        for i, j in itertools.combinations(range(n), 2):
            if random.random() < p:
                graph[i].append(j)
                graph[j].append(i)
        for adj in graph:
            random.shuffle(adj)

        matching = find_perfect_matching(graph)
        assert (matching is not None) == _has_perfect_matching(graph)
        if matching is not None:
            assert _is_valid(graph, matching)