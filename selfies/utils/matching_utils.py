import heapq
import itertools
from collections import deque
from typing import List, Optional


def find_perfect_matching(graph: List[List[int]]) -> Optional[List[int]]:
    """Finds a perfect matching for an undirected graph (without self-loops).

    The graph may contain odd cycles (e.g., 5-membered aromatic rings), so
    Edmonds' blossom algorithm is used.

    :param graph: an adjacency list representing the input graph.
    :return: a list representing a perfect matching, where j is the i-th
        element if nodes i and j are matched. Returns None, if the graph cannot
        be perfectly matched.
    """

    # start with a maximal matching for efficiency
    matching = _greedy_matching(graph)

    unmatched = set(i for i in range(len(graph)) if matching[i] is None)
    while unmatched:

        # find augmenting path which starts at root, and flip it
        root = unmatched.pop()
        other_end = _augment_matching(graph, root, matching)

        if other_end is None:
            return None
        unmatched.discard(other_end)

    return matching

'''
def find_perfect_matching(graph: List[List[int]]) -> Optional[List[int]]:
    """Finds a perfect matching for an undirected graph (without self-loops).

    :param graph: an adjacency list representing the input graph.
    :return: a list representing a perfect matching, where j is the i-th
        element if nodes i and j are matched. Returns None, if the graph cannot
        be perfectly matched.
    """

    # start with a maximal matching for efficiency
    matching = _greedy_matching(graph)

    unmatched = set(i for i in range(len(graph)) if matching[i] is None)
    while unmatched:

        # find augmenting path which starts at root
        root = unmatched.pop()
        path = _find_augmenting_path(graph, root, matching)

        if path is None:
            return None
        else:
            _flip_augmenting_path(matching, path)
            unmatched.discard(path[0])
            unmatched.discard(path[-1])

    return matching
'''


def _greedy_matching(graph):
    matching = [None] * len(graph)
    free_degrees = [len(graph[i]) for i in range(len(graph))]
    # free_degrees[i] = number of unmatched neighbors for node i

    # prioritize nodes with fewer unmatched neighbors
    node_pqueue = [(free_degrees[i], i) for i in range(len(graph))]
    heapq.heapify(node_pqueue)

    while node_pqueue:
        _, node = heapq.heappop(node_pqueue)

        if (matching[node] is not None) or (free_degrees[node] == 0):
            continue  # node cannot be matched

        # match node with first unmatched neighbor
        mate = next(i for i in graph[node] if matching[i] is None)
        matching[node] = mate
        matching[mate] = node

        for adj in itertools.chain(graph[node], graph[mate]):
            free_degrees[adj] -= 1
            if (matching[adj] is None) and (free_degrees[adj] > 0):
                heapq.heappush(node_pqueue, (free_degrees[adj], adj))

    return matching


def _augment_matching(graph, root, matching):
    """Searches for an augmenting path starting at the unmatched node
    ``root`` (Edmonds' blossom algorithm). If one exists, the matching is
    augmented in-place and the other end of the path is returned. Otherwise,
    None is returned and the matching is left unchanged.

    An alternating tree is grown from ``root``. Its nodes are "even" (the
    root, or reached via a matched edge) or "odd" (reached via an unmatched
    edge), and only even nodes are expanded. An edge between two even nodes
    closes an odd cycle (a "blossom"), which is contracted into one even node.
    """
    assert matching[root] is None

    n = len(graph)
    parents = [None] * n  # tree parent of each node
    base = list(range(n))  # base[v]: contracted blossom containing v
    in_tree = [False] * n  # True for even nodes
    in_tree[root] = True
    node_queue = deque([root])  # even nodes that still have to be expanded

    def lowest_common_base(a, b):
        """Returns the base of the blossom closed by the edge (a, b), i.e.,
        where the tree paths from the even nodes a and b to the root meet.
        """
        seen = [False] * n
        while True:
            a = base[a]
            seen[a] = True
            if matching[a] is None:
                break  # reached root
            # go up two edges (matched edge, then tree edge) to an even node
            a = parents[matching[a]]

        while True:
            b = base[b]
            if seen[b]:
                return b
            b = parents[matching[b]]

    def mark_blossom_path(v, cur_base, child, in_blossom):
        """Walks up from the even node v to the blossom base, flagging the
        nodes on the way as part of the blossom. ``child`` is the node across
        the closing edge: parents are re-pointed to it so that a path can
        later pass through the blossom in either direction.
        """
        while base[v] != cur_base:
            in_blossom[base[v]] = True
            in_blossom[base[matching[v]]] = True
            parents[v] = child
            child = matching[v]
            v = parents[matching[v]]

    while node_queue:
        node = node_queue.popleft()

        for adj in graph[node]:
            if base[node] == base[adj] or matching[node] == adj:
                continue

            if adj == root or (matching[adj] is not None
                               and parents[matching[adj]] is not None):
                # adj is even too: contract the new blossom
                cur_base = lowest_common_base(node, adj)
                in_blossom = [False] * n
                mark_blossom_path(node, cur_base, adj, in_blossom)
                mark_blossom_path(adj, cur_base, node, in_blossom)

                # former odd nodes of the blossom are now even: expand them
                for v in range(n):
                    if in_blossom[base[v]]:
                        base[v] = cur_base
                        if not in_tree[v]:
                            in_tree[v] = True
                            node_queue.append(v)

            elif parents[adj] is None:
                # adj is not in the tree yet: add it as an odd node
                parents[adj] = node
                if matching[adj] is None:
                    # augmenting path found: flip it back up to the root
                    v = adj
                    while v is not None:
                        pv = parents[v]
                        ppv = matching[pv]
                        matching[v] = pv
                        matching[pv] = v
                        v = ppv
                    return adj

                mate = matching[adj]
                in_tree[mate] = True
                node_queue.append(mate)

    return None
    
'''
def _find_augmenting_path(graph, root, matching):
    assert matching[root] is None

    # run modified BFS to find path from root to unmatched node
    other_end = None
    node_queue = deque([root])

    # parent BFS tree - None indicates an unvisited node
    parents = [None] * len(graph)
    parents[root] = [None, None]

    while node_queue:
        node = node_queue.popleft()

        for adj in graph[node]:
            if matching[adj] is None:  # unmatched node
                if adj != root:  # augmenting path found!
                    parents[adj] = [node, adj]
                    other_end = adj
                    break
            else:
                adj_mate = matching[adj]
                if parents[adj_mate] is None:  # adj_mate not visited
                    parents[adj_mate] = [node, adj]
                    node_queue.append(adj_mate)

        if other_end is not None:
            break  # augmenting path found!

    if other_end is None:
        return None
    else:
        path = []
        node = other_end
        while node != root:
            path.append(parents[node][1])
            path.append(parents[node][0])
            node = parents[node][0]
        return path


def _flip_augmenting_path(matching, path):
    for i in range(0, len(path), 2):
        a, b = path[i], path[i + 1]
        matching[a] = b
        matching[b] = a
'''