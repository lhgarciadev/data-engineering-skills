# Identity and Network Access

[`statefulness-and-the-one-way-door.md`](statefulness-and-the-one-way-door.md) establishes what makes this domain different: the resource holds the thing you cannot recreate. That property is what makes the security boundary around a data store a different problem from the one around an application. An application endpoint exposes the operations it implements right now; a data store endpoint exposes the accumulated history. Loose authorization on an application scopes the damage to what a request can do; loose authorization on a warehouse scopes it to everything ever written.

Three independent controls decide that boundary: **who the pipeline is** (identity), **where it can be reached from** (network placement), and **whether the bytes are readable off the medium** (encryption). This file covers the first two, because they answer one question together — who can reach the data and from where. Reachability is an access question, not a scrambling one, which is why network placement sits here rather than beside the key material. The third control, and the secrets left over once identity has done its work, is [`encryption-and-secrets.md`](encryption-and-secrets.md). None substitutes for another, and the most common failure across both files is believing the third covers the first.

## A pipeline has nobody sitting in front of it

Almost all access-control writing assumes a human at the other end: an MFA prompt, a session, a login. A scheduled job has none of those, and nobody to challenge. The naive resolution hands the job a credential — an access key, a password, a key file — turning the problem into "where do we keep the secret", which nobody has ever solved well.

All three major providers offer instead an identity attached to the compute, from which credentials are obtained rather than stored. **The term differs by provider, and the terms are not interchangeable.**

**AWS — the term is `IAM role`.** The definition carries the point: "a role does not have standard long-term credentials such as a password or access keys associated with it. Instead, when you assume a role, it provides you with temporary security credentials for your role session." For EC2 the delivery vehicle is a separate object, the **instance profile**, which "contains the role and can provide the role's temporary credentials to an application that runs on the instance." The subtype **service role** is "an IAM role that a service assumes to perform actions on your behalf." With a role "you don't have to distribute long-term credentials".

**Azure — the term is `managed identity`**, in two variants, **system-assigned** and **user-assigned**. Microsoft's recommendation contradicts the popular default: "User-assigned managed identities … are the recommended managed identity type for Microsoft services."

Two precision points. First, **`workload identity` is not Azure's word for this.** In Microsoft Entra it is the genus, not the species: "In Microsoft Entra, workload identities are applications, service principals, and managed identities." Applications and service principals *do* carry a secret or a certificate, so the broader term names the category containing the thing you were avoiding. Second, **the credential still exists**: "Managed identities eliminate the need for developers to manage these credentials", and "credentials are fully managed, rotated, and protected by Azure … Credentials aren't even accessible to you." The platform owns its lifecycle.

Note two renames, because most material predates them: `Managed Service Identity (MSI)` is superseded — "Managed identities for Azure is the new name for the service formerly known as Managed Service Identity (MSI)" — and `Azure Active Directory` / `Azure AD` is now **Microsoft Entra ID**.

**Google Cloud — the term is `attached service account`, not "service account".** A service account by itself is not the credential-free variant; the alternatives include "create a service account key and use it in any environment." The credential-free variant is attached to the resource: "you can specify a user-managed service account that the resource uses as its default identity. This process is known as attaching the service account to the resource." Its credentials are **short-lived** and "obtained automatically".

## Compute that runs outside the provider

A real pipeline is rarely all in one place: the build runs in a CI system, an extractor on a server in a datacentre, the transform in the cloud. The axis that matters is whether the mechanism reaches compute the provider does not host.

- **AWS** has two routes. **IAM Roles Anywhere** covers "workloads such as servers, containers, and applications that run outside of AWS", using X.509 certificates from a certificate authority registered "as a trust anchor". Read its scope limit first: "the trust boundary is established at the account level … There is no automatic integration with organization-wide controls." The second route, **OIDC federation**, is the natural one for CI/CD — an external identity provider issues a JWT, exchanged "for temporary security credentials in AWS that map to an IAM role".
- **Azure** does reach outside, so the flat claim that a managed identity only works inside Azure is false for a hybrid pipeline. Two routes, federating different objects. **Workload identity federation** trusts tokens from an external IdP, and the federable object is always "a user-assigned managed identity or app registration" — never a system-assigned one; it covers "workloads running on any Kubernetes cluster" and "other workloads running in compute platforms outside of Azure". Separately, **Azure Arc-enabled servers** brings machines "hosted outside of Azure, on your corporate network or with another cloud provider" into Azure as resources, after which they "can use managed identities" — system-assigned in that case. The rule: a managed identity requires the compute to be an Azure resource, Azure Arc is how an outside machine becomes one, and otherwise use workload identity federation over a user-assigned managed identity or an app registration.
- **Google Cloud** uses **Workload Identity Federation**, "the preferred way to configure identities for external workloads", usable "with workloads that authenticate using X.509 client certificates; that run on Amazon Web Services (AWS) or Azure; on-premises Active Directory; deployment services, such as GitHub and GitLab; and with any identity provider (IdP) that supports OpenID Connect (OIDC) or Security Assertion Markup Language (SAML) V2.0." Two access modes, whose difference you should not collapse: **direct access**, granting IAM roles to the federated principal, and **service account impersonation**. Google recommends direct access, with a hedge to keep: "some APIs have limitations." Inside Google Cloud the GKE-specific mechanism is **Workload Identity Federation for GKE**, previously `GKE Workload Identity`.

Whether a service can be reached this way belongs to the **ecosystem fit** axis in [`choosing-a-managed-service.md`](choosing-a-managed-service.md) — the axis most often skipped, and a service your identity plane cannot reach will be reached by a stored key instead.

## Least privilege on a data store: the interesting permission is bulk read

Access-control reviews are trained on write and delete, because those break things. For a data platform the operation that ends careers is **read**, at volume, and it is the permission handed out most casually — it feels harmless, it unblocks an analyst immediately, and nothing visibly changes when you grant it. A broad read grant is the exfiltration surface, and unlike a bad write it leaves the system working perfectly.

**Distinguish reading a table from reading the bytes underneath it.** A warehouse or query engine enforces its controls at its own layer: views projecting a subset of columns, row-level predicates, masking, audit of every statement. If the same data is files in object storage and a principal holds a read grant at the storage layer, the engine is not in the path — the files can be read whole, unfiltered, without the engine's audit trail. Two grants that sound alike ("read access to the customer data") authorize very different blast radii depending on the layer they were written at.

**The access boundary and the contract boundary should be the same boundary.** The table you expose deliberately, with a declared schema and compatibility rules, is the interface. The files beneath it carry no compatibility promise. A storage-layer read grant lets a consumer couple to that detail, giving you a consumer whose expectations you never agreed to and cannot see: a data-contract failure that arrived through a permissions change.

## Network placement

The other independent control is reachability: a public endpoint answers anyone who resolves its name and presents a credential, a private path only networks you attach.

A public *data* endpoint is a different class of exposure from a public application one. **The blast radius is the corpus, not the request** — an application endpoint leaks what the compromised operation touches, a store leaks accumulated history, including everything deleted from the systems of record, never the landing zone. And **nothing fails closed in front of it**: an application validates, filters, rate-limits and logs, a data endpoint has authorization alone in the path, and the credential you could not eliminate works from anywhere until this path stops it.

**The private path is a named product**, checked 2026-08-12: AWS **PrivateLink** (**interface VPC endpoint**), **Azure Private Link** (**private endpoint**), Google Cloud **Private Service Connect** (**endpoint**). Meter shape: [`sizing-and-the-cost-model.md`](sizing-and-the-cost-model.md). All three are regional by default, with named ways out: `cross Region endpoint`, `Global reach`, `global access`. Azure's endpoint "must be deployed in the same region and subscription as the virtual network"; its target need not be.

**AWS's gateway endpoint is not PrivateLink**, in AWS's words: "Gateway endpoints do not use AWS PrivateLink". It works by route table, not DNS; instances reaching S3 or DynamoDB through one "access the service using its public endpoint". Both types exist for both services.

Placement is *in addition to* identity: a private path does not make an over-broad read grant safe, it relocates the over-permissioned reader. **Not settled here**: what disabling public access does, differing by provider and service.

## Common mistakes

| Mistake | Why it hurts | Fix |
|---|---|---|
| Calling a managed identity a "workload identity", or a Google Cloud identity a bare "service account" | In Microsoft Entra, workload identity also covers applications and service principals, which carry a secret; a Google Cloud service account can have a key | Use `IAM role` (+ `instance profile`), `managed identity` and `attached service account`, each only for its own provider |
| Claiming a managed identity cannot work outside Azure | Azure Arc-enabled servers makes an outside machine an Azure resource with a system-assigned managed identity | Otherwise use workload identity federation over a **user-assigned** managed identity or an app registration |
| Reviewing engine grants and storage grants separately | Views, row filters, masking and audit live at the engine; a storage-layer read grant bypasses all of them | Review both layers as one question; a principal holding both is a finding |
| Treating a private network path as a substitute for least privilege | It limits *where from*, not *how much* | Require identity, network placement and key policy to each hold alone |
