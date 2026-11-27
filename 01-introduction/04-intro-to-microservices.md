# Lesson 4 — Intro to Microservices

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 1:** Introduction &nbsp;·&nbsp; **Completed:** November 27, 2026

| Previous | Course | Next |
|:---|:---:|---:|
| Lesson 3 (notes not written yet) | [Course index](../README.md) | [Lesson 5: Intro to Containers →](05-intro-to-containers.md) |

---

**On this page**

| Section | What it covers |
|:---|:---|
| [Revision summary](#revision-summary) | The whole lesson on one screen |
| [Words to know](#words-to-know) | Every term, in plain words |
| [1. The monolith: one big application](#1-the-monolith-one-big-application) | The traditional way of building an application |
| [2. Microservices: small services that talk through APIs](#2-microservices-small-services-that-talk-through-apis) | Splitting the application into pieces |
| [3. The benefits of microservices](#3-the-benefits-of-microservices) | Resilience, flexible scaling, easy deployment, and more |
| [4. The costs of microservices](#4-the-costs-of-microservices) | What you give up, and when a monolith is the better choice |
| [5. Microservices in the cloud](#5-microservices-in-the-cloud) | Where ECS, Lambda, and other clouds fit |
| [Common mix-ups](#common-mix-ups) | Wrong ideas beginners often have |
| [Test yourself](#test-yourself) | Four quiz questions |
| [Practical notes](#practical-notes) | Real-world advice |
| [My notes / practice](#my-notes--practice) | Hands-on tasks |
| [FAQ](#faq) | Questions and answers |

---

### Revision summary

```mermaid
flowchart LR
    subgraph BUILD["How you build the application"]
        MONO["Monolith<br/>one big program"] -->|"split into"| MS["Microservices<br/>small programs that<br/>talk through APIs"]
    end
    subgraph AWS["How AWS runs it"]
        CT["Containers<br/>one package per service"] --> ECS["Amazon ECS and Fargate<br/>run the containers"]
    end
    MS -->|"each one is packaged as a"| CT
    classDef now fill:#1f6feb,stroke:#58a6ff,color:#ffffff
    classDef next fill:#3d444d,stroke:#8b949e,color:#ffffff
    class MONO,MS now
    class CT,ECS next
```

**Why it matters:** ECS and Fargate run containers, and a container works best when it holds one small program. Microservices are how you split an application into those small programs.

#### Monolith and microservices

A monolith is an application built and deployed as one single program. A microservice is a small program that does one job and runs on its own; several of them talking through APIs make one application.

| | Monolith | Microservices |
|:---|:---|:---|
| Shape | One big program | Many small programs, one job each |
| How parts talk | Function calls inside one program | An API, usually over HTTP |
| A bug in one part | Can crash the whole app | Stops only that one feature |
| Scaling | Copy the whole app | Add copies of only the busy service |
| Releasing a change | Rebuild and redeploy everything | Redeploy one service |
| Languages | One for the whole app | Each service can use its own |

#### Benefits and costs

Microservices give you independence between the parts of an application. You pay for that independence with network calls and more programs to run.

| Benefits | Costs |
|:---|:---|
| Resilience: one failed service stops only its own feature. | Network calls: slower than calls inside one program, and they can fail. |
| Flexible scaling: add copies of only the busy service (*horizontal scaling*). | Harder debugging: one request can cross many services. |
| Easy deployment: replace one service without touching the rest. | More to run: many programs to deploy, monitor, and secure. |
| Technology freedom, agility, and reusable services for other apps. | Separate data: each service should own its data, not share one database. |

#### Deployment strategies

A deployment strategy is the plan for moving requests from the old version of a service to the new one. A load balancer, such as AWS Elastic Load Balancing (ELB), does the moving, and Amazon ECS supports all four strategies.

| Strategy | How requests move to the new version | Use it when |
|:---|:---|:---|
| Rolling update | Old copies are replaced a few at a time. | You want the simplest release. |
| Blue/green | A full new copy (green) runs next to the old (blue), then all requests move at once. | You need a clean switch and a fast way back. |
| Canary | A small share, such as 10%, moves first, then the rest at once. | A few real users should try the new version first. |
| Linear | Equal shares move at fixed intervals, such as 10% every few minutes. | You want a slow, steady move. |

#### Where microservices run

A cloud provider supplies the platform that starts, stops, and scales your services. On AWS, microservices run as containers on Amazon ECS or as functions on AWS Lambda; Google Cloud has GKE and Azure has AKS.

#### When to use each approach

| Choice | Use it when | Example |
|:---|:---|:---|
| Monolith | The app and team are small, or the product is still changing. | A three-person startup building its first version. |
| Microservices | Parts must scale, change, or fail on their own, and several teams work on the app. | An online shop where search traffic is ten times checkout traffic. |

#### Key takeaways

- **A team lead wants to split a two-week-old tool into eight services:** Keep it a monolith for now. Split a part out later, when it clearly needs to scale or change on its own.
- **The checkout page fails whenever recommendations have a bug:** Move recommendations into its own service, and let checkout show nothing when that service fails.
- **A manager expects the AWS bill to drop after moving to microservices:** It drops only if each service is scaled down when quiet. Many small services each have a minimum cost.

---

### Words to know

| Term | Plain meaning |
|:---|:---|
| Application | A program that people use, such as a website for a customer service team. |
| Component | One part of an application, such as the reporting feature. |
| Monolith (monolithic application) | An application built and deployed as one single program. "Monolith" means "one big stone." |
| Microservice | A small program that does one job and runs on its own. Several microservices together make one application. |
| API (Application Programming Interface) | An agreed list of requests one program can send to another, and the answers it gets back. |
| Tightly coupled | Parts that depend on each other so closely that changing one forces changes in the others. |
| CRM (Customer Relationship Management) | Software that stores and manages customer details, such as names, phone numbers, and support cases. |
| Reporting engine | The part of an application that builds reports, such as "support cases closed this month." |
| Instance | One running copy of a program. Three instances means three copies running at once. |
| Horizontal scaling | Handling more work by adding more copies of a program. Vertical scaling instead gives one copy a bigger machine. |
| Resilience | The ability to keep working when one part fails. |
| Container | A package that holds a program and everything it needs to run. [Lesson 5](05-intro-to-containers.md) covers containers. |
| Container orchestration | Software that starts, stops, places, and restarts containers for you across many machines. |
| Amazon ECS (Elastic Container Service) | The AWS service that runs and manages containers. |
| AWS Lambda | An AWS service that runs a small piece of your code when something triggers it, with no server for you to manage. |
| Kubernetes | A popular open-source container orchestration system. |
| Load balancer | A service that spreads incoming requests across the running copies of a program. On AWS, this is Elastic Load Balancing (ELB). |
| Deployment strategy | The plan for replacing the old version of a service with the new one. |
| Eventual consistency | Data that can be briefly out of date in one service after another service changes it, then catches up. |

---

### 1. The monolith: one big application

A monolith is an application whose parts all live in one program. You build, deploy, and run that one program on a server, so every part depends on every other part.

#### The running example

A company has a **customer service application** that support agents use all day. It has four parts: a **web interface**, a **CRM tool**, a **reporting engine**, and a **database**. The web interface is the pages agents see. The CRM holds customer details, the reporting engine builds reports, and the database stores all records. This lesson follows that one app, first as a monolith and then as microservices.

A monolith is like a combination washer-dryer. When the dryer breaks, you often lose the washer too, because they share one machine.

```mermaid
flowchart TB
    subgraph SERVER["One server"]
        subgraph APP["Customer service application (one program)"]
            WEB["Web interface"]
            CRM["CRM tool"]
            REP["Reporting engine"]
            DBA["Database code"]
        end
        DB[("Database")]
    end
    AGENT["Support agent's browser"] --> WEB
    APP --> DB
    classDef box fill:#9a6700,stroke:#d29922,color:#ffffff
    class WEB,CRM,REP,DBA box
```

#### Why it causes problems

| Drawback | What it means in the customer service app |
|:---|:---|
| Tightly coupled | The CRM code calls the reporting code directly. Changing one can break the other. |
| Scaling issues | The CRM is slow. To speed it up, you must run a second copy of the *whole* application, including reports nobody needs more of. |
| Deployment challenges | A developer fixes one typo in the CRM screen. The team must rebuild, retest, and redeploy everything. |
| Debugging complexity | An error could come from any of the four parts, all mixed together. |

> **Remember this:** In a monolith, everything lives together, so everything breaks, scales, and ships together.

---

### 2. Microservices: small services that talk through APIs

A microservice is a small, separate program that does one job, such as customer records. The services of one application run on their own and talk to each other only through an API.

Think of a restaurant kitchen. One cook does grills, another salads, another desserts, and they pass orders on the same ticket format. If the dessert cook is off sick, you can still order a steak.

```mermaid
flowchart LR
    AGENT["Support agent's browser"] --> WEB["Web interface service"]
    WEB -->|"API call"| CRM["CRM service"]
    WEB -->|"API call"| REP["Reporting service"]
    CRM --> CRMDB[("Customer data")]
    REP --> REPDB[("Report data")]
    classDef svc fill:#1a7f37,stroke:#3fb950,color:#ffffff
    class WEB,CRM,REP svc
```

Each service keeps its own data. Section 4 explains why.

#### What an API call looks like

The web interface needs customer 42's details, so it sends this HTTP request to the CRM service:

```text
GET http://crm-service/customers/42
```

The CRM service answers in JSON, a common text format for data:

```json
{
  "id": 42,
  "name": "Maria Lopez",
  "phone": "555-0100",
  "openCases": 2
}
```

The web interface does not know how the CRM service found that answer. It relies only on the agreed request and answer shape, and that agreement is the API. Because the services exchange only HTTP and JSON, each can use its own language. The CRM could be a .NET web API like my `MyWebApi` sample app, and the reporting service could be Python like my `Python_App`.

> **Remember this:** A microservice does one job and talks to the others only through its API.

---

### 3. The benefits of microservices

The benefits of microservices all come from one fact: each service runs, scales, and ships on its own. AWS lists them on its [microservices page](https://aws.amazon.com/microservices/).

| Benefit | Plain meaning | In the customer service app |
|:---|:---|:---|
| Resilience | One broken service does not crash the others. | Reports crash, but agents can still look up and update customers. |
| Flexible scaling | You add copies of only the busy service (*horizontal scaling*), and remove them later. | Three CRM copies on Monday mornings; extra reporting copies at month end. |
| Easy deployment | You replace one service without touching the rest. | CRM version 2 ships with no change to the web interface or reports. |
| Technology freedom | Each service can use its own language. | The CRM in .NET, the reports in Python. |
| Agility | Small teams build and release in parallel. | The CRM team releases without waiting for the reports team. |
| Reusable code | A service built for one job can serve other apps too. | The sales app reuses the CRM service. |

```mermaid
flowchart LR
    AGENT["Support agent"] --> WEB["Web interface<br/>working"]
    WEB --> CRM["CRM service<br/>working"]
    WEB -.->|"request fails"| REP["Reporting service<br/>DOWN"]
    CRM --> DB[("Customer data<br/>working")]
    classDef ok fill:#1a7f37,stroke:#3fb950,color:#ffffff
    classDef bad fill:#cf222e,stroke:#ff7b72,color:#ffffff
    class WEB,CRM,DB ok
    class REP bad
```

Resilience works only if the web interface copes with a failed call. For example, it shows "Reports are unavailable right now" instead of an error page. Amazon ECS handles the scaling for you: you set how many copies of each service should run.

#### Releasing a new version: deployment strategies

A deployment strategy is the plan for moving requests from version 1 of one service to version 2. A load balancer (on AWS, Elastic Load Balancing) sends each request to one version, and ECS calls the four strategies `ROLLING`, `BLUE_GREEN`, `CANARY`, and `LINEAR`. A later lesson shows how to set them.

| Strategy | What happens with the CRM service | Use it when |
|:---|:---|:---|
| Rolling update | ECS replaces version 1 copies with version 2 copies a few at a time. Both versions answer requests for a short while. | You want the simplest release, and both versions can safely run side by side for a few minutes. |
| Blue/green | Version 2 (green) starts as a full copy next to version 1 (blue). After checks, all requests move to green at once. Blue stays ready for a quick switch back. | You need a clean switch and a fast way back, and can pay for two full copies for a short time. |
| Canary | A small share, such as 10%, goes to version 2 first. If it works, all remaining requests move at once. | You want a few real users to try version 2, so a bug reaches as few people as possible. |
| Linear | Requests move in equal steps over time, such as 10% more every few minutes. | You want a slow, steady move, with time to watch each step. |

The canary name comes from coal miners, who carried a canary to warn them of bad air. Version 2 plays the canary: if it has a bug, only a few users see it.

> **Remember this:** Rolling swaps copies a few at a time. Blue/green switches everything at once. Canary tests on a few users first. Linear moves in equal steps.

---

### 4. The costs of microservices

The costs of microservices are the extra work that comes from running many programs instead of one. AWS itself says a monolith "may be more appropriate in some cases" ([Implementing Microservices on AWS](https://docs.aws.amazon.com/whitepapers/latest/microservices-on-aws/microservices-on-aws.html)).

| Cost | Example in the customer service app |
|:---|:---|
| Network calls | The web interface now calls the CRM over the network. Each call takes longer and can time out. |
| Harder debugging | One slow page might involve three services. You must trace the request across all of them. |
| More to run | You deploy, monitor, and secure three programs instead of one. |
| Data split across services | A task that updates the CRM and the reports must handle one update working and the other failing. |

#### Why each service should own its data

A shared database ties the services back together. For example, the reporting team renames a column in a shared table, and the CRM service breaks even though nobody touched its code. AWS says "each component of a microservices-based application maintains its own data" ([Distributed data management](https://docs.aws.amazon.com/whitepapers/latest/microservices-on-aws/distributed-data-management.html)). Other services ask for that data through the API. The trade-off is *eventual consistency*: data can be briefly out of date between services.

> **Remember this:** Microservices trade one big problem (a tangled program) for many small ones (a network of programs). Make that trade only when you need it.

---

### 5. Microservices in the cloud

Running microservices in the cloud means the cloud provider supplies the platform that starts, stops, and scales your services. Without the cloud, your team would have to build that platform in its own data centre.

AWS defines microservices as small, independent services that communicate over well-defined APIs. It says they make applications easier to scale and faster to develop ([AWS: What are microservices?](https://aws.amazon.com/microservices/)).

| Where it runs | What runs | Use it when |
|:---|:---|:---|
| Amazon ECS (with EC2 or Fargate) | Each microservice runs as one or more containers. ECS starts, stops, and restarts them. | The service runs all the time, such as a web API, or needs full control of its runtime. |
| AWS Lambda | Each microservice runs as a function that starts when a request or event arrives. | The service runs in short bursts, such as resizing an uploaded image, and you want no servers. |
| Amazon EKS, Google Kubernetes Engine (GKE), or Azure Kubernetes Service (AKS) | Containers managed by Kubernetes, on AWS, Google Cloud, or Azure. | Your team already uses Kubernetes, or must run on more than one cloud. |

A later lesson compares ECS on EC2 with ECS on Fargate. All these platforms package microservices as containers, usually built with Docker ([my Docker overview notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/01_01_DockerOverview.md)).

#### A real microservices app you already know

The example voting app from my Docker Compose notes is a small microservices application. Five services work together, in three languages:

![The example voting app: a Python vote service, a .NET worker, a Node.js result service, Redis, and a Postgres database](../images/04-voting-app-architecture.png)

| Service | Language or product | Job |
|:---|:---|:---|
| `vote` | Python | Shows the voting page and saves each vote to Redis. |
| `redis` | Redis | Holds new votes in a queue. |
| `worker` | .NET | Moves votes from Redis into the database. |
| `db` | PostgreSQL | Stores the vote totals. |
| `result` | Node.js | Shows the live results page. |

[The voting app in my Docker Compose notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/05_DockerCompose/01_Introduction.md) runs all five on one machine with Docker Compose. On AWS, ECS does the same job across many machines.

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "Microservices means the code is tiny." | "Micro" means each service has one focused job. The service can still have thousands of lines of code. |
| "If one microservice fails, nothing breaks at all." | Only that feature stops, and only if the other services handle the failed call well. |
| "Blue/green and canary deployments are the same thing." | Both run the new version next to the old one. Blue/green moves all requests at once. Canary moves a small share first. |
| "Microservices are always better than a monolith." | They add network calls, harder debugging, and more to run. A small app is often better as a monolith. |
| "Microservices can all share one database." | That ties them back together. Each service should own its data and share it through its API. |
| "Horizontal scaling means a bigger server." | That is vertical scaling. Horizontal scaling adds more copies of the program. |

---

### Test yourself

<details>
<summary>1. The reporting service in a microservices app crashes. What can support agents still do?</summary>

They can still use the web interface, look up and update customers in the CRM, and save records. Only reporting is unavailable.
</details>

<details>
<summary>2. The CRM part of an application is slow, but reporting is fine. How does microservices scaling differ from monolith scaling here?</summary>

With microservices, you add copies of only the CRM service. With a monolith, you must copy the whole application, including the reporting code.
</details>

<details>
<summary>3. A team sends 10% of requests to version 2 of a service, checks it, then sends the rest. What is this release called, and how is blue/green different?</summary>

It is a canary deployment. Blue/green runs a full copy of version 2 and moves all requests to it at once. The old version stays ready for a quick switch back.
</details>

<details>
<summary>4. Name two costs of microservices that a monolith does not have.</summary>

Any two of these. Calls between services go over the network and can fail. Debugging means tracing a request across services. There are more programs to deploy, monitor, and secure. Data is split across services.
</details>

---

### Practical notes

#### Cost

- Each running service costs money. Ten small services can cost more than one monolith, because each needs its own minimum CPU and memory.
- Flexible scaling saves money only if you actually scale down when demand drops. ECS can do this automatically, as a later lesson shows.

#### Design

- Split by business job, such as "customers" or "billing," not by technical layer, such as "all database code."
- Keep each API stable. To change it, add a new version instead of breaking the old one, because other services depend on it.
- Make every service cope with a failed call to another service, for example with a timeout and a friendly message.

#### Real-world pitfalls

- Teams often split an application too early, before they know which parts change together. Splitting a working monolith later is common and fine.
- A "distributed monolith" is a set of services that must all be deployed together. It has the costs of microservices with none of the benefits.

---

## My notes / practice

These tasks run only on your own computer with Docker Desktop. They do not use AWS and cost nothing.

- [ ] **Split an app on paper.** Pick an application you use, such as an online shop. List four microservices it could have, the job of each, and one API request between two of them.
- [ ] **Run the voting app.** Open a terminal and run:

  ```powershell
  # Go to the voting app folder in my Docker notes (I only read and run it, I do not edit it)
  cd C:\Projects\Personal\Docker\Github\Nirajp82\DockerAndKubernetes\05_DockerCompose\example-voting-app-main

  # -f picks the Compose file that uses prebuilt images from Docker Hub, so nothing needs building
  # up starts all five services; -d runs them in the background
  docker compose -f docker-compose.images.yml up -d
  ```

  Open `http://localhost:8080` to vote and `http://localhost:8081` to see the results.
- [ ] **See resilience.** Stop only the worker service, then vote again:

  ```powershell
  # stop halts one service and leaves the other four running
  docker compose -f docker-compose.images.yml stop worker
  ```

  The voting page still works, but the results stop updating. Start the worker again with `docker compose -f docker-compose.images.yml start worker` and watch the results catch up.
- [ ] **See horizontal scaling.** Run three copies of the worker:

  ```powershell
  # --scale worker=3 runs three copies of the worker service
  docker compose -f docker-compose.images.yml up -d --scale worker=3
  # ps lists the running containers; you should see three worker containers
  docker compose -f docker-compose.images.yml ps
  ```

- [ ] **Clean up.** Remove everything the tasks created:

  ```powershell
  # down stops and removes the containers and the network; -v also removes the db-data volume
  docker compose -f docker-compose.images.yml down -v
  ```

---

## FAQ

**Q1. What is a "monolithic application"?**
A monolithic application is one big program that holds every feature. All its parts are built, deployed, and run together as a single piece.

**Q2. What is a "microservice"?**
A microservice is a small program that does one job, such as managing customer records. Several microservices work together to make one application.

**Q3. What does "API" mean?**
An API is an agreed list of requests one program can send to another, and the answers it will get back. Microservices usually send these requests over HTTP and get answers in JSON.

**Q4. Can two microservices in the same application use different programming languages?**
Yes. They only need to follow the same API, so one can be written in .NET and another in Python.

**Q5. What happens to the whole application when one microservice crashes?**
Only the feature that the crashed service provides stops working. The other services keep running, as long as they handle the failed call sensibly.

**Q6. What does "horizontal scaling" mean?**
Horizontal scaling means handling more work by running more copies of a program. Vertical scaling instead moves one copy to a bigger machine.

**Q7. What is a "canary deployment"?**
A canary deployment sends a small share of requests, such as 10%, to the new version of a service first. If the new version works, all remaining requests move to it and the old version is stopped.

**Q8. What are the downsides of microservices?**
Calls between services go over the network, so they are slower and can fail. Debugging is harder, and you have more programs to deploy, monitor, and secure.

**Q9. Should all microservices in an application share one database?**
No. AWS recommends that each microservice keeps its own data and shares it through its API, because a shared database ties the services back together.

**Q10. Where do microservices run on AWS?**
They run as containers on Amazon ECS, or as functions on AWS Lambda.

**Q11. (Real world) A team lead asks you to split a two-week-old internal tool into eight microservices. How do you answer?**
Suggest keeping it as a monolith for now. The tool is small and still changing, so microservices would add cost and complexity without a clear gain. Split out a service later if one part needs to scale or change on its own.

**Q12. (Real world) Your company's checkout page goes down every time the product-recommendation feature has a bug. What do you propose?**
Move recommendations into its own microservice, and make the checkout page show no recommendations when that service fails. Then a recommendation bug can no longer stop customers from paying.

**Q13. (Real world) A manager says, "We moved to microservices, so the AWS bill must go down." How do you answer?**
Not automatically. Microservices only save money if each service is scaled down when it is quiet. Many small services each have a minimum cost, so the bill can go up if nobody manages scaling.

---

| Previous | Course | Next |
|:---|:---:|---:|
| Lesson 3 (notes not written yet) | [Course index](../README.md) | [Lesson 5: Intro to Containers →](05-intro-to-containers.md) |
