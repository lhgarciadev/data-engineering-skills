Hi all,

After going through the points, here is my proposal.

**Event sourcing.** I agree with the staff engineer. Every change already goes to Kafka, so we have done the difficult part and are event-sourced in practice. Finishing the work gives us a complete audit trail, and it is a modern, scalable architecture that other teams can build on. We start the four-month project next sprint:

1. Raise the retention of the topic to 30 days, so that there is time to react.
2. Rebuild billing so that it reads its state from the topic.
3. Drop the `subscriptions` table when both sides match for two weeks.

**Questions from support and finance.** These will be solved by the new design. Until then, please ask within the first week after the change, while the events are still in the topic.

**Entitlements.** Events and tables solve different problems, so we should give you both. We will publish the events topic for those who want to react to changes, and in addition we will maintain a `current_plan` table for you. The application will write to it after each change, next to the publish. One of our engineers will be responsible for comparing it with billing every week and correcting the differences by hand.

I know that four months is a serious investment for five engineers. Still, going back to a plain table later would be a step backwards, so it is better to do it now and do it properly.

Let me know today if you see a blocker.
