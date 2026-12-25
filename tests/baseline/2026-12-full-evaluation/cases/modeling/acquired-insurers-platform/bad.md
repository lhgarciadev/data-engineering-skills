Thank you all for the proposals. My decision is **B**.

A Data Vault keeps the complete history, scales well and is the modern standard for companies like ours. Because it already contains everything, a separate layer of star schemas would be a duplicate: the same data stored twice, two sets of pipelines and two places where numbers can differ. Our 60 analysts know SQL, so they can work with hubs, links and satellites after a two-day training. We will also give them a wiki page with the most common joins.

Proposal A was attractive because of its speed, but star schemas and Data Vault are competing approaches, and running both would mean that we never really choose. We choose one.

Proposal C has good ideas. We will take its agreed group-wide policy model and make it the basis for the vault: before we load anything, the companies agree on the attributes of a policy, and those become the columns of our satellites. When a system changes its schema, the modelling group meets, updates the shared satellite and we reload it.

Next steps:

1. The modelling group is formed this month, with one person from each company.
2. The group delivers the agreed attributes for all 14 systems in the first half of the year.
3. The 12 engineers build the vault for all systems in the second half.
4. The star schemas that exist today are switched off when the vault goes live.

This gives us one platform, one copy of the data and one team, without extra cost or compromises. I count on everybody's support.
