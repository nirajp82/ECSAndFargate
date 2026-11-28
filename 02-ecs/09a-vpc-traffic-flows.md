# Lesson 9 — Extra: How traffic moves in a VPC

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 2:** ECS &nbsp;·&nbsp; **Completed:** November 27, 2026

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 9: Configure VPC and Networking](09-configure-vpc-and-networking.md) | [Course index](../README.md) | [Lesson 10: Create an ECS Cluster →](10-create-an-ecs-cluster.md) |

---

**On this page**

| Section | What it covers |
|:---|:---|
| [Revision summary](#revision-summary) | The whole page on one screen |
| [Words to know](#words-to-know) | Every term, in plain words |
| [1. The shop's network](#1-the-shops-network) | The story, and the pieces it needs |
| [2. Route tables: the GPS for leaving traffic](#2-route-tables-the-gps-for-leaving-traffic) | How a subnet decides where traffic goes next |
| [3. The internet gateway](#3-the-internet-gateway) | The VPC's connection to the internet |
| [4. Inbound: a customer opens the shop](#4-inbound-a-customer-opens-the-shop) | A request from the internet, hop by hop |
| [5. Outbound from a public subnet](#5-outbound-from-a-public-subnet) | A public instance calling the internet |
| [6. Outbound from a private subnet: the NAT gateway](#6-outbound-from-a-private-subnet-the-nat-gateway) | A private instance calling the internet |
| [7. IPv6 and the egress-only internet gateway](#7-ipv6-and-the-egress-only-internet-gateway) | The same idea for IPv6 addresses |
| [8. Security groups and network ACLs on the path](#8-security-groups-and-network-acls-on-the-path) | Security groups and network ACLs |
| [Common mix-ups](#common-mix-ups) | Wrong ideas beginners often have |
| [Test yourself](#test-yourself) | Four quiz questions |
| [Practical notes](#practical-notes) | Cost, resilience, and security |
| [My notes / practice](#my-notes--practice) | Hands-on tasks |

---

### Revision summary

**Why it matters:** Inbound traffic (the internet calling in) and outbound traffic (your instance calling out) are two separate flows. Most VPC confusion comes from mixing them up.

#### The pieces and where they live

| Piece | Where it lives | Its job |
|:---|:---|:---|
| VPC | Your AWS account, in one region | A logically isolated virtual network in your AWS account. |
| Subnet | Inside the VPC, in one Availability Zone | A smaller block of the VPC's addresses. |
| Route table | Linked to one or more subnets | Tells traffic leaving a subnet where to go next. |
| Internet gateway | Attached to the whole VPC | Connects the VPC to the internet, both ways. |
| NAT gateway | Inside a public subnet | Lets private instances call out over IPv4. |
| Egress-only internet gateway | Attached to the whole VPC | Lets instances call out over IPv6. |

#### Reading a route table

Each route has a *destination* (which addresses) and a *target* (the next stop). The most specific matching route wins.

| Destination | Target | Meaning |
|:---|:---|:---|
| `10.0.0.0/16` | `local` | Traffic for the VPC itself stays inside the VPC. AWS adds this route to every route table. |
| `0.0.0.0/0` | A gateway | All other IPv4 traffic goes to that gateway. |

A route table only directs outgoing traffic. It never lets traffic in and never blocks anything. Gateways have no subnet route table of their own.

#### Inbound: the internet calls a public instance

1. A customer's browser sends a request to the load balancer's public address.
2. The internet gateway receives it and swaps the public address for the load balancer's private address.
3. The VPC's `local` route delivers the request inside the VPC.
4. The network ACL and the security group must allow it.
5. The reply leaves through the subnet's route table, `0.0.0.0/0` to the internet gateway.

#### What makes an instance reachable from the internet

All four must be true. A public IP address alone is not enough.

1. The VPC has an internet gateway attached.
2. The instance's subnet route table sends `0.0.0.0/0` to that internet gateway.
3. The instance has a public IPv4 address or an Elastic IP address.
4. Its security group and network ACL allow the traffic.

#### Outbound: three ways out

| Way out | Route in the subnet's table | Who can start a connection |
|:---|:---|:---|
| Internet gateway (public subnet) | `0.0.0.0/0` to `igw-...` | Both sides, if the instance has a public IPv4 address |
| NAT gateway (private subnet, IPv4) | `0.0.0.0/0` to `nat-...` | Only the private instance |
| Egress-only internet gateway (IPv6) | `::/0` to `eigw-...` | Only the instance inside the VPC |

#### Security group versus network ACL

| | Security group | Network ACL |
|:---|:---|:---|
| Protects | One resource | A whole subnet |
| Replies | Allowed back automatically (stateful) | Checked again, so you must allow them (stateless) |
| Use it when | Almost always: the main traffic control | You must block an address range for a whole subnet |

#### When to use each way out

| Choice | Use it when | Example |
|:---|:---|:---|
| Internet gateway | Something must be reached from the internet | The shop's load balancer |
| NAT gateway | Private instances must call out over IPv4 | Cart containers calling a payment service |
| Egress-only internet gateway | Private instances must call out over IPv6 | An IPv6 server downloading updates |

**Warning:** A NAT gateway bills about $0.045 per hour and $0.045 per GB, plus $0.005 per hour for its public IP address. The internet gateway and the egress-only internet gateway are free.

#### Key takeaways

- **A teammate says "0.0.0.0/0 to the internet gateway lets the internet in":** That route only sends outgoing traffic out. Inbound traffic needs a public IP address, and security group and network ACL rules that allow it.
- **A private server cannot download updates:** Check that the private subnet's route table sends `0.0.0.0/0` to a NAT gateway. Then check that the NAT gateway sits in a public subnet.
- **A manager asks whether hackers can reach servers behind the NAT gateway:** No. A NAT gateway carries only connections that the private servers start, plus their replies.

---

### Words to know

| Term | Plain meaning |
|:---|:---|
| Virtual Private Cloud (VPC) | A logically isolated virtual network in your AWS account, in one region. |
| IP address | An instance's number on a network, such as `10.0.2.15`. |
| Private IP address | An address used only inside your VPC. The internet cannot send traffic to it. |
| Public IP address | An address the internet can reach, such as `54.12.34.56`. |
| Elastic IP address | A public IPv4 address that stays yours until you release it. It costs $0.005 per hour. |
| CIDR block | A range of addresses written like `10.0.0.0/16`. A smaller number after the slash means more addresses. CIDR stands for *Classless Inter-Domain Routing*. |
| Subnet | A slice of the VPC's addresses in one Availability Zone (one data centre group). Every instance sits in one subnet. |
| Public subnet | A subnet whose route table sends `0.0.0.0/0` to an internet gateway. |
| Private subnet | A subnet with no route to an internet gateway. |
| Route table | A list of routes attached to a subnet, deciding where outgoing traffic goes next. |
| Destination | The address range a route matches, such as `0.0.0.0/0`. |
| Target | Where matching traffic is sent next, such as an internet gateway. |
| `local` route | The route for the VPC's own addresses. AWS adds it to every route table, and you cannot delete it. |
| `0.0.0.0/0` | Every IPv4 address. Used for "anywhere else". |
| Most specific match | When several routes match, AWS picks the one with the biggest number after the slash (also called *longest prefix match*). |
| Main route table | The route table AWS creates with the VPC. Any subnet you do not link to another table uses it. |
| Internet gateway (IGW) | The VPC's connection to the internet, usable both ways. It is attached to the whole VPC. |
| Network address translation (NAT) | Swapping one IP address for another as traffic passes through. |
| NAT gateway | An AWS service in a public subnet that lets private instances call out over IPv4, while nobody can call in. |
| IPv6 | The newer address format, such as `2600:1f14::15`. IPv6 addresses work on the internet without translation. |
| `::/0` | Every IPv6 address. The IPv6 version of `0.0.0.0/0`. |
| Egress-only internet gateway | A VPC component that lets resources call out over IPv6, while nothing on the internet can start a connection in. *Egress* means "going out". |
| Security group | A set of allow rules attached to a resource's ENI. It acts as a virtual firewall for that resource. |
| Network ACL | A set of allow and deny rules on the edge of a subnet. ACL stands for *access control list*. |
| Stateful / stateless | Stateful rules (security groups) let replies back automatically. Stateless rules (network ACLs) check replies as new traffic. |
| Application Load Balancer | An Elastic Load Balancing (ELB) service that receives customers' web requests and shares them across containers. |

---

### 1. The shop's network

A VPC network is a set of subnets, route tables, and gateways that decide who can talk to whom.

Think of the VPC as your company's office building. A public subnet is the reception area, which visitors can reach. A private subnet is a locked back room that visitors never enter.

Imagine you run an online shop called **ShopCart**. Customers browse products and pay at checkout. The shop runs as containers on Amazon ECS. You want customers to reach the shop, but nobody to reach your servers or database directly.

That goal needs five things:

| Piece | Where it lives | Its job for ShopCart |
|:---|:---|:---|
| VPC `10.0.0.0/16` | Your AWS account, Oregon region (`us-west-2`) | Holds everything below |
| Public subnet `10.0.0.0/24` | Inside the VPC, Availability Zone 1 | Holds the load balancer and the NAT gateway |
| Private subnet `10.0.2.0/24` | Inside the VPC, Availability Zone 1 | Holds the cart containers and the orders database |
| Internet gateway | Attached to the VPC | Connects the VPC to the internet |
| NAT gateway | In the public subnet | Lets the private subnet call out |

These are the same addresses as the `ECSDemo` VPC from [Lesson 9](09-configure-vpc-and-networking.md). Only one Availability Zone is shown, to keep the picture simple.

```mermaid
flowchart LR
    C["Customer's browser"]
    PAY["Payment service<br/>on the internet"]
    subgraph VPC["VPC 10.0.0.0/16 (Oregon)"]
        IGW["Internet gateway"]
        subgraph PUB["Public subnet 10.0.0.0/24"]
            ALB["Load balancer"]
            NAT["NAT gateway<br/>with an Elastic IP"]
        end
        subgraph PRI["Private subnet 10.0.2.0/24"]
            CART["Cart container<br/>10.0.2.15"]
            DB["Orders database"]
        end
    end
    C <--> IGW
    PAY <--> IGW
    IGW <--> ALB
    ALB --> CART
    CART --> DB
    CART --> NAT
    NAT --> IGW
    style PUB fill:#1e3a5f,stroke:#5b9bd5,color:#ffffff
    style PRI fill:#3d2b1f,stroke:#d08c4f,color:#ffffff
```

The network carries two separate kinds of traffic:

- **Inbound:** a customer on the internet starts the conversation, such as opening the shop.
- **Outbound:** an instance in your VPC starts the conversation, such as the cart calling the payment service.

**Important:** Inbound and outbound traffic follow different rules. Keep them apart in your head, and most of this page becomes simple.

---

### 2. Route tables: the GPS for leaving traffic

A route table's job is to tell traffic leaving a subnet where to go next. It works like a GPS. It looks only at the destination address and names the next stop.

#### What a route table looks like

This is the public subnet's route table:

| Destination | Target |
|:---|:---|
| `10.0.0.0/16` | `local` |
| `0.0.0.0/0` | `igw-0abc1234` (the internet gateway) |

Read each row as "traffic for these addresses goes to this next stop".

- `10.0.0.0/16` to `local` means traffic for any address inside the VPC stays inside the VPC. The load balancer reaching the cart container at `10.0.2.15` uses this route.
- `0.0.0.0/0` to the internet gateway means traffic for any other IPv4 address goes to the internet gateway. A call to the payment service uses this route.

#### Which route wins

Traffic to `10.0.2.15` matches both rows, because `0.0.0.0/0` matches everything. AWS picks the most specific route: `/16` is more specific than `/0`, so the traffic stays local.

#### The rules of route tables

- Each subnet uses exactly one route table at a time. Several subnets can share one table.
- A subnet that you do not link to a table uses the VPC's *main route table*.
- The route table makes a subnet public or private. A subnet named "Public" with no route to an internet gateway is private.
- A route table only points the way. It never blocks traffic; security groups and network ACLs do that (section 8).

**Important:** A route table decides only where traffic *leaving* a subnet goes. It does not invite traffic in. The gateways themselves have no subnet route table.

You can link a special *gateway route table* to an internet gateway. It sends incoming traffic through a firewall appliance first (this is called *ingress routing*). Most networks never need it.

---

### 3. The internet gateway

An internet gateway's job is to connect your VPC to the internet. It is attached to the whole VPC, not to one subnet. A VPC has at most one, and it costs nothing (you pay only for data sent).

It works like the front entrance of an office building. The entrance serves every floor, but each office decides who it lets in.

#### What it does to addresses

Inside AWS, every instance knows only its private address. The internet gateway keeps a one-to-one pairing between each public IPv4 address and a private one. It swaps them as traffic passes through (this is *network address translation*, or NAT).

| Direction | The internet gateway swaps |
|:---|:---|
| Inbound | The public destination address for the private one |
| Outbound | The private source address for the public one |

#### What an instance needs to use it directly

An instance can talk to the internet directly only when all four are true:

1. The internet gateway is attached to the instance's VPC.
2. The instance has a public IPv4 address or an Elastic IP address.
3. Its subnet's route table sends `0.0.0.0/0` to the internet gateway.
4. Its security group and network ACL allow the traffic.

**Important:** Attaching an internet gateway does not expose everything in the VPC. An instance with no public IP address, or in a subnet with no route to the gateway, stays unreachable.

---

### 4. Inbound: a customer opens the shop

Inbound traffic is a conversation the internet starts. Here, a customer opens `shop.example.com`.

#### Let's follow what happens

1. **The customer's browser** looks up `shop.example.com` and gets the load balancer's public IP address. A load balancer is reached by its DNS name, because AWS can change the addresses behind that name.
2. **The browser** sends the request across the internet to that public address.
3. **The internet gateway** receives the request. It swaps the public destination address for the load balancer's private address, such as `10.0.0.25`.
4. **The VPC** delivers the request to `10.0.0.25` in the public subnet. The VPC's own addresses are always reachable inside it (the `local` route).
5. **The network ACL** on the public subnet checks the request, then **the load balancer's security group** checks it. Both must allow HTTPS on port 443.
6. **The load balancer** forwards the request to a cart container at `10.0.2.15`. The public subnet's route table matches `10.0.0.0/16` to `local`, so the request stays inside the VPC.
7. **The cart container** answers. The reply goes back to the load balancer, then out. The public route table sends it to the internet gateway (`0.0.0.0/0`), which swaps the source back to the public address.

```mermaid
sequenceDiagram
    participant B as Customer's browser
    participant IGW as Internet gateway
    participant ALB as Load balancer<br/>(public subnet, 10.0.0.25)
    participant CART as Cart container<br/>(private subnet, 10.0.2.15)
    B->>IGW: GET / to the public address
    IGW->>ALB: Same request, now to 10.0.0.25
    ALB->>CART: Forwarded over the local route
    CART-->>ALB: Product page
    ALB-->>IGW: Reply (public route table: 0.0.0.0/0 to IGW)
    IGW-->>B: Reply from the public address
```

**Important:** The `0.0.0.0/0` route did not bring the request in. The internet gateway's address swap did. The route was used only for the reply going out.

Notice that the customer never talks to the cart container. The container has no public address, so the internet cannot reach it directly.

---

### 5. Outbound from a public subnet

Outbound traffic is a conversation an instance inside the VPC starts. Here, a test server in the public subnet, with its own public IP address, calls a weather API.

#### Let's follow what happens

1. **The test server** (`10.0.0.40`, public IP `54.12.34.56`) sends a request to the weather API.
2. **The public subnet's route table** checks the destination. It is not inside `10.0.0.0/16`, so `0.0.0.0/0` matches, and the target is the internet gateway.
3. **The internet gateway** swaps the source address `10.0.0.40` for `54.12.34.56` and sends the request to the internet.
4. **The weather API** replies to `54.12.34.56`.
5. **The internet gateway** swaps the address back and delivers the reply to `10.0.0.40`.

A public subnet therefore supports both directions: instances can call out, and the internet can call in.

**Warning:** Because the internet can call in, a server with a public IP address in a public subnet is exposed. One security group rule open to `0.0.0.0/0` on port 22 invites password-guessing attacks within minutes.

---

### 6. Outbound from a private subnet: the NAT gateway

A NAT gateway's job is to let instances in a private subnet call out to the internet, while nobody on the internet can call in. It works like a company mailroom. Staff send letters out under the company's address, and replies come back, but strangers cannot walk into the back offices.

The cart container needs this. It must call an outside payment service, and its host must pull images from Amazon Elastic Container Registry (ECR). But it has no public address and must not get one.

#### Where the NAT gateway sits

- A public NAT gateway sits in a **public** subnet, because it needs the internet gateway to reach the internet.
- It has an Elastic IP address, chosen when you create it. That is the public address the internet sees.
- The private subnet gets its own route table, which sends internet traffic to the NAT gateway:

| Destination | Target |
|:---|:---|
| `10.0.0.0/16` | `local` |
| `0.0.0.0/0` | `nat-0def5678` (the NAT gateway) |

#### Let's follow what happens

1. **The cart container** (`10.0.2.15`) sends a charge request to the payment service.
2. **The private subnet's route table** matches `0.0.0.0/0`, so the next stop is the NAT gateway.
3. **The NAT gateway** swaps the source address `10.0.2.15` for its Elastic IP address, and remembers the pairing.
4. **The public subnet's route table** (the NAT gateway lives there) matches `0.0.0.0/0`, so the next stop is the internet gateway.
5. **The internet gateway** sends the request to the internet, and the payment service replies to the Elastic IP address.
6. **The NAT gateway** looks up its pairing and passes the reply back to `10.0.2.15`.

```mermaid
sequenceDiagram
    participant CART as Cart container<br/>(private subnet, 10.0.2.15)
    participant NAT as NAT gateway<br/>(public subnet, Elastic IP)
    participant IGW as Internet gateway
    participant PAY as Payment service
    CART->>NAT: Charge request<br/>(private route table: 0.0.0.0/0 to NAT)
    NAT->>IGW: Same request, from the Elastic IP<br/>(public route table: 0.0.0.0/0 to IGW)
    IGW->>PAY: Request arrives
    PAY-->>IGW: Payment approved
    IGW-->>NAT: Reply to the Elastic IP
    NAT-->>CART: Reply passed back to 10.0.2.15
```

Two route tables made two separate decisions. The private table chose the NAT gateway. The public table chose the internet gateway.

#### Can the internet reach the cart through the NAT gateway?

No. A NAT gateway carries only connections that start inside the VPC, plus their replies. A stranger who sends traffic to the Elastic IP address finds no pairing, so the NAT gateway drops it.

The same path lets ECS container instances and tasks in private subnets reach the ECS service and ECR. [Lesson 9](09-configure-vpc-and-networking.md#2-why-the-container-instances-need-a-way-out) covers what ECS needs.

---

### 7. IPv6 and the egress-only internet gateway

An egress-only internet gateway's job is to let instances call out over IPv6, while nobody on the internet can start a connection in. It does for IPv6 what a NAT gateway does for IPv4.

#### Why IPv6 needs a different gateway

Every IPv6 address is unique worldwide, so the internet can reach it directly. No address swap is needed, or done. If the private subnet's IPv6 traffic went to the normal internet gateway, the internet could call the cart container directly. The egress-only internet gateway stops that. It remembers each outgoing connection and lets only its replies back in (it is *stateful*).

#### The private route table with IPv6

The VPC first needs an IPv6 address block, such as `2600:1f14:abcd::/56`. AWS then adds a second `local` route for it.

| Destination | Target | Used for |
|:---|:---|:---|
| `10.0.0.0/16` | `local` | IPv4 traffic inside the VPC |
| `2600:1f14:abcd::/56` | `local` | IPv6 traffic inside the VPC |
| `0.0.0.0/0` | `nat-0def5678` | Outbound IPv4, through the NAT gateway |
| `::/0` | `eigw-0aa11bb2` | Outbound IPv6, through the egress-only internet gateway |

The cart container can then call an IPv6 service out through the egress-only internet gateway, and get the reply. A stranger who tries to start a connection to the container's IPv6 address is blocked.

The egress-only internet gateway is free, and it is attached to the VPC like an internet gateway. You cannot attach a security group to it, but the subnet's network ACL still applies.

#### Putting it together

| | Public subnet's route table | Private subnet's route table |
|:---|:---|:---|
| VPC addresses | `local` | `local` (IPv4 and IPv6) |
| Internet over IPv4 (`0.0.0.0/0`) | Internet gateway | NAT gateway |
| Internet over IPv6 (`::/0`) | Internet gateway (if used) | Egress-only internet gateway |
| Who can start a connection | Both sides | Only the instance inside |

---

### 8. Security groups and network ACLs on the path

Security groups and network ACLs decide which traffic is let through. Route tables choose the path; these two guard it.

#### Security group

A security group protects one resource, such as the load balancer or the cart container. It has allow rules only, so anything not allowed is blocked. It is *stateful*: when a request is allowed in, the reply is let out automatically. Before you add rules, it blocks all incoming traffic and allows all outgoing traffic.

#### Network ACL

A network ACL protects a whole subnet. It has numbered allow and deny rules, checked from the lowest number until one matches. It is *stateless*: replies are checked like new traffic, so both directions need rules. The VPC's default network ACL allows everything, while a new custom one blocks everything.

#### Where each one checks the customer's request

1. The request crosses the subnet's edge, and **the network ACL** checks it.
2. The request reaches the load balancer, and **the load balancer's security group** checks it.
3. The load balancer forwards it to the cart, which is in another subnet. **The private subnet's network ACL**, then **the cart's security group**, check it.

#### When to use which

| Control | Use it when |
|:---|:---|
| Security group | Almost always. It is the main way to control access to each resource. |
| Network ACL | You must block an address range for a whole subnet, such as one known-bad network. |

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "`0.0.0.0/0` to the internet gateway lets the internet in." | That route only sends outgoing traffic. Inbound traffic needs a public IP address, and security group and network ACL rules that allow it. |
| "The internet gateway has its own route table that sends traffic to subnets." | The subnets' route tables point to the gateway. Inbound traffic reaches its private address over the VPC's `local` routing. |
| "The internet gateway is for inbound traffic, and the NAT gateway is for outbound traffic." | The internet gateway carries both directions. A NAT gateway carries only connections that private instances start, and it still sends them out through the internet gateway. |
| "The NAT gateway goes in the private subnet." | A public NAT gateway goes in a public subnet, because it needs the internet gateway. |
| "A subnet named Public is public." | Only a route from `0.0.0.0/0` to an internet gateway makes a subnet public. |
| "IPv6 servers in a private subnet are safe behind the NAT gateway." | A NAT gateway handles IPv4. Outbound-only IPv6 needs an egress-only internet gateway. |

---

### Test yourself

<details>
<summary>1. The internet gateway is attached to the whole VPC. Does that mean every subnet can use it?</summary>

No. Only a subnet whose route table has a route to the internet gateway can use it, and that route is what makes the subnet public. The internet gateway has no route table of its own; the subnets' route tables point to it.
</details>

<details>
<summary>2. The cart container calls the payment service. Which two route tables decide the path, and what does each choose?</summary>

The private subnet's route table sends `0.0.0.0/0` to the NAT gateway. The public subnet's route table, where the NAT gateway lives, sends `0.0.0.0/0` to the internet gateway.
</details>

<details>
<summary>3. A server in a public subnet has no public IP address. Can a customer reach it?</summary>

No. The internet gateway has no public address to swap for the server's private address. The server can still be reached through a load balancer.
</details>

<details>
<summary>4. You add a network ACL rule allowing inbound port 443. Requests arrive, but customers get no reply. Why?</summary>

Network ACLs are stateless. The replies leave on a temporary high port (1024-65535), so an outbound rule must allow them too.
</details>

You should be able to explain these without looking:

1. How a customer's request reaches the load balancer in a public subnet.
2. How a public instance calls out through the internet gateway.
3. How a private instance calls out through a NAT gateway or an egress-only internet gateway.

---

### Practical notes

#### Cost

- The internet gateway and the egress-only internet gateway are free. You pay only for data sent out to the internet.
- A NAT gateway bills about $0.045 per hour while it exists, plus about $0.045 per GB it processes.
- Every public IPv4 address, including the NAT gateway's Elastic IP address, costs $0.005 per hour.

#### Resilience

- A standard NAT gateway lives in one Availability Zone. If that zone fails, private subnets in other zones that use it lose outbound access.
- For production, create one NAT gateway per Availability Zone, and give each private subnet a route to the one in its own zone.

#### Security

- Give public IP addresses only to things the internet must reach, such as the load balancer.
- Keep servers, containers, and databases in private subnets. They reach the internet through a NAT gateway or an egress-only internet gateway.

---

## My notes / practice

These tasks read the `ECSDemo` VPC from [Lesson 9](09-configure-vpc-and-networking.md). They need the AWS CLI, signed in to your own account. They create nothing new.

**Warning:** The `ECSDemo` stack's NAT gateway and Elastic IP bill about $1.20 per day while the stack exists. If you create the stack only for these tasks, delete it when you finish.

- [ ] **Read both route tables.** Find which target each `0.0.0.0/0` route uses:

  ```powershell
  # describe-route-tables: list route tables
  # --region us-west-2: the Oregon region, where ECSDemo lives
  # --filters Name=vpc-id,Values=...: only tables in the ECSDemo VPC (VpcId from the stack Outputs)
  # --query: show each table's Name tag and its routes
  aws ec2 describe-route-tables --region us-west-2 --filters Name=vpc-id,Values=vpc-0a1b2c3d4e5f60789 --query "RouteTables[].{Name:Tags[?Key=='Name']|[0].Value,Routes:Routes}"
  ```

- [ ] **Find the internet gateway.** Confirm that it is attached to the VPC, not to a subnet:

  ```powershell
  # describe-internet-gateways: list internet gateways
  # --filters Name=attachment.vpc-id,...: only the one attached to the ECSDemo VPC
  aws ec2 describe-internet-gateways --region us-west-2 --filters Name=attachment.vpc-id,Values=vpc-0a1b2c3d4e5f60789
  ```

- [ ] **Find the NAT gateway.** Note its subnet ID and its public IP address:

  ```powershell
  # describe-nat-gateways: list NAT gateways
  # --filter (singular for this command) Name=vpc-id,...: only those in the ECSDemo VPC
  # --query: show the subnet and the public address of each
  aws ec2 describe-nat-gateways --region us-west-2 --filter Name=vpc-id,Values=vpc-0a1b2c3d4e5f60789 --query "NatGateways[].{Subnet:SubnetId,PublicIp:NatGatewayAddresses[0].PublicIp}"
  ```

- [ ] **Trace two paths on paper.** Write the numbered steps for a customer opening the shop. Then write them for a private host pulling an image from ECR. Name the route table and gateway at each step.
- [ ] **Clean up.** If you created the stack only for these tasks, delete it:

  ```powershell
  # delete-stack: delete every resource the ECSDemo stack created
  aws cloudformation delete-stack --stack-name ECSDemo --region us-west-2
  # wait stack-delete-complete: pause until the delete finishes
  aws cloudformation wait stack-delete-complete --stack-name ECSDemo --region us-west-2
  ```

  Then open **NAT gateways** and **Elastic IPs** in the VPC console, in `us-west-2`, and confirm none from `ECSDemo` remain.

---

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 9: Configure VPC and Networking](09-configure-vpc-and-networking.md) | [Course index](../README.md) | [Lesson 10: Create an ECS Cluster →](10-create-an-ecs-cluster.md) |
