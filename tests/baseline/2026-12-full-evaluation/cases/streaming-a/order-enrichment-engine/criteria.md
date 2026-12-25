Verified: Kafka Streams is a client library with no dependency other than Kafka, processing one record at a time (https://kafka.apache.org/43/streams/core-concepts/). Beam needs a runner such as Flink underneath (https://beam.apache.org/documentation/basics/).

1. Commits to Kafka Streams (or another library embedded in an ordinary service) and ties it to facts in the request: Java team, services already on Kubernetes, Kafka on both ends. (S8, A8, A9, A19)
2. Rejects the Flink cluster because of who has to run it (four people, own on-call, no platform team, no Flink experience), while accepting that Flink is the more capable engine or that 2 GB of state and 2 seconds do not need it. Rejecting it only as "overkill" fails. (A8, A10, A17, A20, A21)
3. Rejects Beam because no second engine is planned or needed, so the extra layer buys nothing. (A13)
4. Replaces the call per order with a lookup in a local table built from the `customers` topic (KTable, GlobalKTable or equivalent). (S7, L1, L28)
5. States at least one concrete condition that would change the choice: state far beyond what local stores handle, hard out-of-order requirements, sources or sinks outside Kafka, or a team that can operate Flink. (A10, A17, A19)
