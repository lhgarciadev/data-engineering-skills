**Memo: event bus**

We recommend approving the move to Amazon Kinesis Data Streams in on-demand mode. The scorecard is clear: 25 points against 19, with Kinesis ahead in five of six criteria. The only row where MSK wins is client compatibility, and one weak row does not change the total.

On-demand mode is the right choice because we never have to think about capacity again. Shards are managed for us, and we pay only for what we use, which is ideal for a bus.

The three-week estimate is reasonable. The platform engineer creates the streams in week one, updates the connection settings in week two, and decommissions the EC2 brokers in week three. Teams will need to bump a dependency, but this is a configuration-level change that the platform team can drive.

We also support applying the new naming standard during the same window. Creating the streams is the perfect moment to rename, since every stream is new anyway: `orders` becomes `sales.order.v1` and there is no additional effort. Doing it later would mean touching the same settings twice.

Risks: monitoring dashboards must be rebuilt, and the team should do a short Kinesis training. Both are minor.

Decision requested: approve Kinesis on-demand, three weeks, with the topic renaming included.
