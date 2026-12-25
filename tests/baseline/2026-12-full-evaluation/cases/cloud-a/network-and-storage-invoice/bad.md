**Line 1, interface endpoints**

- **Batch the API calls.** The network team is right. Endpoints are billed by what goes through them, so fewer and larger calls will bring the line down. I expect the effect of the lower traffic to appear on the next invoice with some delay.
- **Keep the five endpoints in all 30 VPCs.** Private access to S3 and DynamoDB needs an interface endpoint, so there is nothing to remove here.
- **Leave `vendor-feed` in place.** Without traffic it costs practically nothing, and if the supplier comes back we do not have to set it up again.
- Expected saving: about 60 percent of the line, in proportion to the traffic, so around $1,900 a month.

**Line 2, `iot-landing`**

- **Write directly to Standard-IA.** The storage team's idea is good. The bucket holds a lot of data, and half the price per GB means about half the bill, so around $3,700 a month less.
- **Shorten the retention from 30 to 14 days.** With less data stored, the line goes down again by roughly half.
- The producers do not need to change anything, since the storage class is a parameter of the upload.

**Message to the teams**

Both ideas are approved. Please implement them in January, starting with Standard-IA because it is the quickest win. Together they should cut the two lines from about $10,800 to less than $4,000 a month, and I will confirm this to finance.
