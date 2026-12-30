"""Work out what a compromised system, integration or credential could reach."""

from collections import deque

LEVEL = {"restricted": 3, "confidential": 2, "internal": 1, "public": 0}


def scope(inventory, start):
    """Return the systems that could be reached, and what to revoke first.

    This is the worst case: it assumes an attacker in a system can use every
    integration that starts there. Logs then show what really happened.
    """
    systems, links = inventory["systems"], inventory["integrations"]
    for name, link in links.items():
        if link["from"] not in systems or link["to"] not in systems:
            raise ValueError(f"{name}: unknown system")
    reached, used, queue = {}, {}, deque()

    def reach(system, hops):
        if system not in reached:
            reached[system] = hops
            queue.append(system)

    def take(name, hops):
        """Using one integration exposes its credential, and so every integration sharing it."""
        credential = links[name].get("credential")
        for other, link in links.items():
            if other not in used and (other == name or credential and link.get("credential") == credential):
                used[other] = hops
                reach(link["to"], hops)

    holders = [n for n, link in links.items() if link.get("credential") == start]
    if start in systems:
        reach(start, 0)
    elif start in links or holders:
        for name in [start] if start in links else holders:
            take(name, 1)
    else:
        raise ValueError(f"{start} is not a system, integration or credential in this inventory")
    while queue:
        system = queue.popleft()
        for name, link in links.items():
            if link["from"] == system:
                take(name, reached[system] + 1)

    data = lambda name: LEVEL[systems[name]["data"]]
    revoke = sorted(used, key=lambda n: (used[n], -data(links[n]["to"]), n))
    return {
        "systems": sorted(((n, systems[n]["platform"], systems[n]["data"], hops) for n, hops in reached.items()),
                          key=lambda s: (s[3], -LEVEL[s[2]], s[0])),
        "revoke": [(n, links[n]["auth"], links[n].get("credential"), links[n]["to"]) for n in revoke],
        "no_logs": sorted(n for n in used if not links[n].get("logged")),
    }
