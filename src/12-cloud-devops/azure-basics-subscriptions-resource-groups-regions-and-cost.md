# Azure basics: subscriptions, resource groups, regions and cost

> Type: A · Level: Basic · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A developer creates a large virtual machine for a two-day test and forgets it. Three months later, finance asks who spent the money. Nobody knows, because the machine has no owner name. Someone then deletes the wrong resource group, and the test database is gone.

These problems are about order, not code. Interviewers ask the basics to see if you can work safely in a shared cloud account.

## The idea in plain words

Think of a housing society.

- The **tenant** is the society itself, with its list of members.
- A **subscription** is one wing with its own electricity bill.
- A **resource group** is one flat. Things that belong together stay together.
- A **resource** is one item in the flat, like a fan or a fridge.
- A **region** is the city where the building stands.

If you empty a flat, everything in it goes. In the same way, deleting a resource group deletes everything inside it.

**Azure** is Microsoft's cloud. You rent computers, databases and other services, and you pay for what you use.

## How it works

Azure has levels. Rules and access flow from top to bottom.

```mermaid
flowchart TD
    T[Entra ID tenant: the company] --> MG[Management group: Retail]
    MG --> S1[Subscription: Production]
    MG --> S2[Subscription: Dev and Test]
    S1 --> R1[Resource group: rg-shop-prod-centralindia]
    S2 --> R2[Resource group: rg-shop-dev-centralindia]
    R1 --> A[App Service]
    R1 --> D[(Azure SQL)]
    R1 --> K[Key Vault]
```

1. **Management group:** holds many subscriptions. Large companies set common rules here.
2. **Subscription:** the limit for billing, access and quotas. A **quota** is the most you can create, such as CPU cores.
3. **Resource group:** holds resources with the same life. You create, watch and delete them together.
4. **Resource:** one service that you made, such as a database.

Every action goes through **Azure Resource Manager (ARM)**. The portal, the CLI, Bicep and Terraform all call it. So access rules work the same everywhere.

**Regions and zones** are about place:

- A **region** is a set of data centres in one area. India has Central India (Pune), South India (Chennai), West India (Mumbai) and India South Central (Hyderabad). The Hyderabad region opened in August 2026.
- An **availability zone** is a separate building group inside a region. It has its own power, cooling and network. Not every region has zones. Central India and India South Central do.
- A **region pair** links some regions for recovery. Some services copy data to the paired region.

**Cost** depends on five main things: the service, its size, how long it runs, the region, and the data that leaves Azure.

## Code you would write at work

Create a resource group with owner tags, using the Azure CLI:

```bash
# Tags answer "who owns this?" when the bill comes.
az group create \
  --name rg-shop-dev-centralindia \
  --location centralindia \
  --tags owner=shop-team app=shop env=dev costcentre=1042

# See what is inside before you delete anything.
az resource list --resource-group rg-shop-dev-centralindia --output table
```

Describe resources in a file with **Bicep**. This is called infrastructure as code. You can review it and run it again:

```bicep
// main.bicep: a Linux plan and a web app
param location string = resourceGroup().location
param env string

resource plan 'Microsoft.Web/serverfarms@2023-12-01' = {
  name: 'asp-shop-${env}'
  location: location
  sku: { name: env == 'prod' ? 'P0v3' : 'B1' } // small and cheap outside production
  kind: 'linux'
  properties: { reserved: true }               // "reserved" means Linux here
}

resource app 'Microsoft.Web/sites@2023-12-01' = {
  name: 'app-shop-${env}-${uniqueString(resourceGroup().id)}' // must be unique in the world
  location: location
  identity: { type: 'SystemAssigned' }
  properties: {
    serverFarmId: plan.id
    httpsOnly: true
  }
}
```

Run it from Azure DevOps. First see the changes, then apply them:

```yaml
steps:
  - task: AzureCLI@2
    inputs:
      azureSubscription: 'sc-shop-dev'   # service connection: the pipeline's identity
      scriptType: 'bash'
      scriptLocation: 'inlineScript'
      inlineScript: |
        az deployment group what-if -g rg-shop-dev-centralindia -f main.bicep -p env=dev
        az deployment group create  -g rg-shop-dev-centralindia -f main.bicep -p env=dev
```

Protect production from a wrong delete:

```bash
az lock create --name no-delete --lock-type CanNotDelete \
  --resource-group rg-shop-prod-centralindia
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| On-premises with .NET Framework 4.x | You buy servers. It takes weeks, and you pay before you use them. | "On-premises we planned for the peak. In Azure we scale with the load." |
| Azure classic model (old) | Cloud Services and classic virtual machines, with no resource groups in the normal sense. Now retired. | "The classic model is gone. Everything uses Resource Manager." |
| ARM templates (JSON) | The first infrastructure as code for Resource Manager. Long files. | "We had JSON templates. They work but are hard to read." |
| Bicep and Terraform | Bicep is a short language that becomes ARM JSON. Terraform works with many clouds. | "Bicep is a good fit when the company uses only Azure." |
| AzureRM and Az PowerShell | The old `AzureRM` module is retired. The current one is `Az`. | "Our scripts use the Az module or the az CLI." |

## Interview questions

### Q1. What is the difference between a tenant, a subscription and a resource group?

**Say this first:** The tenant holds the company's users. A subscription is a billing and access boundary inside it. A resource group holds related resources, like the app and database of one project.

<details>
<summary>Deeper answer</summary>

One tenant can have many subscriptions. A subscription trusts exactly one tenant at a time. A resource lives in exactly one resource group. Resource groups cannot sit inside each other.

Many companies use separate subscriptions for production and non-production. Then a mistake in dev cannot touch production, and each bill is clear.

</details>

**Follow-ups:**
- Can you move a resource to another group? (Yes, for many types, but not all.)
- How would you divide 20 apps into subscriptions?

**Avoid saying:** "A subscription is a user account." Users live in the tenant.

### Q2. How do you decide what goes in one resource group?

**Say this first:** Things with the same life go together. If I delete the app, its plan, database and storage should go too. Shared things, like a network or a common Key Vault, get their own group.

<details>
<summary>Deeper answer</summary>

I use one group per app and per environment, such as `rg-shop-prod-centralindia`. This gives three benefits: easy access rules, a clear cost view, and safe cleanup.

A resource group has a location too, but it only stores the group's own details there. Resources inside can be in other regions.

</details>

**Follow-ups:**
- Can a resource group hold resources from two regions? (Yes.)
- What happens when you delete a resource group?

**Avoid saying:** "We keep everything in one group, it is easy to find." It is also easy to delete by mistake.

### Q3. What is the difference between a region, an availability zone and a region pair?

**Say this first:** A region is an area with data centres, like Central India. A zone is a separate building group inside that region. A region pair is two linked regions for a big disaster.

<details>
<summary>Deeper answer</summary>

Match the design to the failure:

- One machine fails: run two or more instances.
- One data centre fails: spread across zones.
- One region fails: keep a copy in a second region.

Each step costs more and adds work. Ask the business how long the app can be down before you choose.

</details>

**Follow-ups:**
- Does a zone-redundant database protect you from a region failure? (No.)
- What is active-active and active-passive?

**Avoid saying:** "Azure keeps my app in many regions by default." You must design and pay for that.

### Q4. How do you choose a region?

**Say this first:** I check four things: distance to users, data laws, which services are there, and the price. For Indian users with Indian data rules, Central India is a common choice.

<details>
<summary>Deeper answer</summary>

Keep the app and its database in the same region. If each query travels to another region, a page with 20 queries becomes very slow. Traffic between regions also costs money. Some new services and AI models are not in every region, so check early.

For financial or health data, ask the compliance team where the data and its backups may stay.

</details>

**Follow-ups:**
- Users are in India and Europe. What do you do?
- Why does the same machine cost more in one region?

**Avoid saying:** "East US, because it is the default." Users in India then get slow pages.

### Q5. What are IaaS, PaaS and SaaS? Give Azure examples.

**Say this first:** IaaS gives machines, like Azure Virtual Machines. PaaS gives a ready platform, like App Service and Azure SQL Database. SaaS gives finished software, like Microsoft 365.

<details>
<summary>Deeper answer</summary>

Going from IaaS to SaaS, you manage less and control less. This split of duties is the **shared responsibility model**. In every model, your data and your users' access stay your job.

A useful example is the same SQL Server in two forms. On a virtual machine, you patch it. In Azure SQL Database, Microsoft patches it.

</details>

**Follow-ups:**
- Where do Azure Functions fit? (serverless, a form of PaaS)
- Which one would you pick for an old WebForms app?

**Avoid saying:** "In the cloud, security is Microsoft's job." It is shared.

### Q6. How do you control and reduce Azure cost?

**Say this first:** First I make cost visible with tags, Cost Management and budgets. Then I remove unused things, make large things smaller, and stop dev machines at night. For steady production load, I buy reservations.

<details>
<summary>Deeper answer</summary>

Common ways to save:

- **Clean up:** old disks, unused IP addresses, empty App Service plans.
- **Right size:** Azure Advisor lists machines with low use.
- **Auto-shutdown:** stop dev machines in the evening.
- **Reservations and savings plans:** promise one or three years for a lower price.
- **Azure Hybrid Benefit:** use Windows and SQL Server licences you own.
- **Dev/Test pricing:** lower rates for non-production, with Visual Studio subscriptions.
- **Storage rules:** move old files to a cooler tier.
- **Logs:** cut noisy logs. They are often a surprise cost.

A budget only sends an alert. It does **not** stop the resources by itself.

</details>

**Follow-ups:**
- The bill doubled this month. How do you find out why? (Cost analysis, grouped by service, then by resource.)
- What is the difference between a reservation and a savings plan?

**Avoid saying:** "I set a budget, so we can never cross it." It only warns you.

### Q7. What is the difference between Azure RBAC, Azure Policy and resource locks?

**Say this first:** RBAC says who can do what. Policy says what is allowed, whoever you are. A lock stops delete or change by mistake.

<details>
<summary>Deeper answer</summary>

**RBAC** means role-based access control. Common roles are Owner, Contributor and Reader. A Contributor can manage resources but cannot give access to others.

**Policy** examples: "only Indian regions" or "every resource must have an owner tag".

**Locks** have two types: `CanNotDelete` and `ReadOnly`. A lock applies to an Owner too, until someone removes it.

Give roles to groups, not to single people. Give the smallest role that works, at the lowest level that works.

</details>

**Follow-ups:**
- Do tags pass from a resource group to its resources? (No, not by default. Policy can do it.)
- What roles does your pipeline need?

**Avoid saying:** "Developers get Owner on the subscription, so nobody is blocked."

### Q8. Why use infrastructure as code instead of the portal?

**Say this first:** With code, every environment is the same, and every change is reviewed. I can also build it again after a disaster. Clicks in the portal are easy to forget and hard to repeat.

<details>
<summary>Deeper answer</summary>

Bicep is **declarative**. You write what you want, not the steps. Running it twice gives the same result. This is called idempotent.

**Drift** means someone changed the portal by hand, so the real setup differs from the file. The `what-if` command shows the difference before you apply.

The portal is still fine for learning and for reading.

</details>

**Follow-ups:**
- Bicep or Terraform? (Bicep for Azure only. Terraform for many clouds, but you must keep its state file safe.)
- How do you keep secrets out of these files? (Key Vault)

**Avoid saying:** "We take screenshots of the portal steps." Screens change, and people skip steps.

### Q9. What is the difference between stopping and deallocating a virtual machine?

**Say this first:** If I shut down Windows from inside, Azure still holds the machine and charges for it. If I deallocate it, the compute charge stops. The portal's Stop button and `az vm deallocate` do that. I still pay for the disks.

<details>
<summary>Deeper answer</summary>

`az vm deallocate` frees the hardware. `az vm stop` alone keeps it, and keeps the charge. The portal's Stop button deallocates. A dynamic public IP address can change after this.

An App Service is different. Stopping the web app does not stop the charge, because the plan still runs. You must delete the plan or move it to a cheaper tier.

</details>

**Follow-ups:**
- Which costs stay when a machine is off?
- How do you save money on an idle dev database?

**Avoid saying:** "Off means free." Check what is still kept for you.

## Mistakes in real projects

1. **No tags.** Nobody knows who owns a costly resource. Fix: require `owner`, `app` and `env` tags with Azure Policy.
2. **Production and dev in one resource group.** A cleanup script deletes both. Fix: separate them, by subscription if you can.
3. **Owner role for everyone.** One wrong click hurts production. Fix: give Reader or Contributor, and only where needed.
4. **Changes by hand in the portal.** The next deployment removes them. Fix: change the Bicep file and use the pipeline.
5. **App and database in different regions.** Pages are slow, and data transfer costs more. Fix: keep them together.

## Compare with

| | Subscription | Resource group | Management group |
| --- | --- | --- | --- |
| Holds | Resource groups | Resources | Subscriptions |
| Main use | Billing, quotas, access | Things with one life | Common rules for many subscriptions |
| Can be nested | No | No | Yes |
| Example | Shop Production | rg-shop-prod-centralindia | Retail division |

## Where I used this

- How does your company divide subscriptions and resource groups?
- Which region do you use, and who chose it?
- Did you ever find a waste of money in Azure? How much did you save?
- Do you create resources by hand, or with Bicep, ARM or Terraform?

## Remember this

- Tenant > management group > subscription > resource group > resource.
- One resource group = things that live and die together.
- Zones protect from a data centre failure. A second region protects from a region failure.
- RBAC = who. Policy = what is allowed. Lock = no delete by mistake.
- A budget warns you. It does not stop the spending.
