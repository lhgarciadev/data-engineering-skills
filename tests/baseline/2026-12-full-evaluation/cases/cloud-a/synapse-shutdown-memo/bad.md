Subject: Synapse migration plan

You are right, Synapse has reached the end of its life and Microsoft is moving everybody to Fabric, so we should act now and not wait for the last moment. I propose the following:

**Freeze.** We stop feature work from January to June. All teams that own pipelines or Spark jobs move them to Fabric during that time. The freeze is painful, but it is the only way to be ready before the service is switched off.

**Existing workloads.** The dedicated SQL pool with 30 TB goes first because finance depends on it. The 22 Spark pools follow as one block. Since they are all going away, we leave their runtimes as they are; upgrading them now would be wasted work.

**New projects.**

- The sales reporting warehouse can start on Synapse in February with the tools the team already knows, and moves together with the rest in the second quarter. Functionally there is no difference between the two platforms.
- The image classification project also goes on Synapse, because it is the only one of the two that offers GPU pools and an external Hive metastore. We will find a solution for it when the time comes.

**First quarter.** Set up the Fabric capacity, train the teams, and migrate the SQL pool.

I will bring the detailed schedule on Thursday.
