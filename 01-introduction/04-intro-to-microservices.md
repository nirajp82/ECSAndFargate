# Lesson 4 — Intro to Microservices

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 1:** Introduction &nbsp;·&nbsp; **Completed:** November 27, 2026

| Previous | Course | Next |
|:---|:---:|---:|
| Lesson 3 (notes not written yet) | [Course index](../README.md) | [Lesson 5: Intro to Containers →](05-intro-to-containers.md) |

---

**Warning:** The video says Google has "a system called Borg that is a Kubernetes container orchestration project." That is not accurate. Borg is Google's internal cluster manager, which it does not sell. Kubernetes is a separate open-source project that grew out of Google's experience with Borg ([Kubernetes blog: Borg, the predecessor to Kubernetes](https://kubernetes.io/blog/2015/04/borg-predecessor-to-kubernetes/)). The Google Cloud service you would actually use is Google Kubernetes Engine (GKE).

**Warning:** The course slides show every microservice reading and writing one shared database. AWS's own guidance is the opposite: "each component of a microservices-based application maintains its own data" ([Implementing Microservices on AWS: Distributed data management](https://docs.aws.amazon.com/whitepapers/latest/microservices-on-aws/distributed-data-management.html)). Section 4 explains why.

---

**On this page**

| Section | What it covers |
|:---|:---|
| [Revision summary](#revision-summary) | The whole lesson on one screen |
| [Words to know](#words-to-know) | Every term, in plain words |
| [The big picture](#the-big-picture) | The parts of the lesson and the running example |
| [1. The monolith: one big application](#1-the-monolith-one-big-application) | The traditional way of building an application |
| [2. Microservices: small services that talk through APIs](#2-microservices-small-services-that-talk-through-apis) | Splitting the application into pieces |
| [3. The benefits of microservices](#3-the-benefits-of-microservices) | Resilience, flexible scaling, easy deployment, and more |
| [4. The costs the course does not mention](#4-the-costs-the-course-does-not-mention) | What you give up, and when a monolith is the better choice |
| [5. Microservices in the cloud](#5-microservices-in-the-cloud) | Where ECS, Lambda, and other clouds fit |
| [Common mix-ups](#common-mix-ups) | Wrong ideas beginners often have |
| [Test yourself](#test-yourself) | Four quiz questions |
| [Practical notes](#practical-notes) | Real-world advice |
| [Recap](#recap) | One line per idea |
| [My notes / practice](#my-notes--practice) | Hands-on tasks |
| [FAQ](#faq) | Questions and answers |

---

### Revision summary

```mermaid
flowchart LR
    subgraph L4["This lesson"]
        MONO["Monolith<br/>one big program"] -->|"split into"| MS["Microservices<br/>small programs that<br/>talk through APIs"]
    end
    subgraph LATER["Later lessons"]
        CT["Containers<br/>package each service"] --> ECS["Amazon ECS and Fargate<br/>run the containers on AWS"]
    end
    MS -->|"each one is packaged as a"| CT
    classDef now fill:#1f6feb,stroke:#58a6ff,color:#ffffff
    classDef next fill:#3d444d,stroke:#8b949e,color:#ffffff
    class MONO,MS now
    class CT,ECS next
```

**Purpose of this lesson:**

1. You want to run real applications on AWS using Amazon ECS and Fargate.
2. ECS and Fargate run containers, and containers work best when each one holds one small, focused program.
3. To get small, focused programs, you must first split your application into pieces. This lesson teaches that way of building software, called *microservices*.
4. Microservices solve a problem: one big application is hard to fix, scale, and update.

**The two ways to build an application:**

- **A monolith** is one big program. Every feature lives in the same code and is deployed together.
- **Microservices** are many small programs. Each does one job and talks to the others through an API.

#### Monoliths

A monolith puts the web pages, the business logic, the reports, and the database access into one program. Every part depends on every other part. A bug in one part can crash the whole application. To give one busy part more power, you must copy the whole application. To change one part, you must rebuild and redeploy everything.

#### Microservices

A microservice is a small program that does one job, such as customer records or reports. Each microservice runs on its own. The services talk to each other through an API, which is an agreed set of requests and answers, usually sent over HTTP. Because every service speaks the same API, each one can be written in a different programming language.

#### The benefits of microservices

- **Resilience:** If one service fails, the rest keep working. Only that one feature stops.
- **Flexible scaling:** You add copies of only the busy service. Adding copies is called horizontal scaling. You can remove copies when demand drops, which saves money.
- **Easy deployment:** A team can release a new version of one service next to the old one, then remove the old one. Nothing else changes.
- **Technology freedom:** Each team picks the language that suits its service, as long as it follows the API.
- **Agility:** Small teams work on separate services at the same time, so features ship faster.

#### The costs of microservices

- Services talk over a network, so each call is slower than a call inside one program and can fail.
- Finding a bug can mean tracing one request across many services.
- You must deploy, monitor, and secure many programs instead of one.
- Each service should own its own data. A shared database ties the services back together.

#### Microservices in the cloud

AWS defines microservices as small, independent services that communicate over well-defined APIs. It says they make applications easier to scale and faster to develop. On AWS, you run microservices in containers with Amazon ECS, or as functions with AWS Lambda. Google Cloud offers Google Kubernetes Engine (GKE), and Microsoft Azure offers Azure Kubernetes Service (AKS).

#### When to use each approach

- **Use a monolith** for a small application, a small team, or a new product whose shape is still changing. For example, a three-person startup building its first version.
- **Use microservices** when parts of the application need to scale, change, or fail independently, and several teams work on it. For example, an online shop where search traffic is ten times the checkout traffic.

#### Key takeaways

- **A manager asks why the whole site went down when only reporting broke:** In a monolith, one failing part can crash everything. Microservices limit the damage to the one broken service.
- **A teammate wants to split a tiny new app into ten services:** Start with a monolith. Split it later, when a part clearly needs to scale or change on its own.
- **A new hire asks where microservices run on AWS:** In containers on Amazon ECS (with EC2 or Fargate), or as AWS Lambda functions.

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
| Horizontal scaling | Handling more work by adding more copies of a program. It is different from vertical scaling, which gives one copy a bigger machine. |
| Resilience | The ability to keep working when one part fails. |
| Container | A package that holds a program and everything it needs to run. [Lesson 5](05-intro-to-containers.md) covers containers. |
| Container orchestration | Software that starts, stops, places, and restarts containers for you across many machines. |
| Amazon ECS (Elastic Container Service) | The AWS service that runs and manages containers. This course is about ECS. |
| AWS Lambda | An AWS service that runs a small piece of your code when something triggers it, with no server for you to manage. |
| Kubernetes | A popular open-source container orchestration system. |

---

### The big picture

| Part | Plain words |
|:---|:---|
| The monolith | The old way: one big program that holds every feature. |
| Microservices | The new way: many small programs, each with one job, talking through an API. |
| The benefits | Failures stay small, busy parts scale alone, and teams release parts on their own. |
| The costs | More moving parts, network calls, and harder debugging. |
| The cloud | AWS, Google Cloud, and Azure provide services that run microservices for you. |

**The running example.** A company has a **customer service application**. Support agents use it all day. It has four parts:

1. A **web interface**: the pages the agents see in their browser.
2. A **CRM tool**: looks up and updates customer details.
3. A **reporting engine**: builds reports for managers.
4. A **database**: stores all the customer records.

This lesson follows that one application, first as a monolith and then as microservices.

---

### 1. The monolith: one big application

#### What it looks like

In a monolith, all four parts live in one program. The developers build one file, the operations team deploys that one file to a server, and everything runs together.

Think of a monolith like a combination washer-dryer. When the dryer part breaks, you often lose the washer too, because they share one machine.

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

The study guide lists four drawbacks:

| Drawback | What it means in the customer service app |
|:---|:---|
| Tightly coupled | The CRM code calls the reporting code directly. Changing one can break the other. |
| Scaling issues | Agents complain the CRM is slow. To speed it up, you must run a second copy of the *whole* application, including reports nobody needs more of. |
| Deployment challenges | A developer fixes one typo in the CRM screen. The team must rebuild, retest, and redeploy the entire application. |
| Debugging complexity | When something goes wrong, the error could come from any of the four parts, all mixed together. |

> **Remember this:** In a monolith, everything lives together, so everything breaks, scales, and ships together.

---

### 2. Microservices: small services that talk through APIs

#### What changes

With microservices, you split the application into separate programs. Each program does one specialised job. Each one runs on its own, and they talk to each other through an API.

Think of a restaurant kitchen. One cook does grills, another does salads, another does desserts. They pass orders using the same ticket format. If the dessert cook is off sick, you can still order a steak.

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

The diagram gives each service its own data. The course slides show one shared database instead. Section 4 explains why AWS recommends separate data.

#### What an API call looks like

The course says the API is "a common language that all the microservices speak." Here is a concrete example. The web interface needs customer 42's details, so it sends this HTTP request to the CRM service:

```text
GET http://crm-service/customers/42
```

The CRM service answers with data in JSON, a common text format for data:

```json
{
  "id": 42,
  "name": "Maria Lopez",
  "phone": "555-0100",
  "openCases": 2
}
```

The web interface does not know or care how the CRM service found that answer. It only relies on the agreed request and answer shape. That agreement is the API.

#### Why the language does not matter

Because the services only exchange HTTP requests and JSON, each one can be written in any language. For example:

- The CRM service could be a .NET web API, like the `MyWebApi` sample app from my Docker course.
- The reporting service could be written in Python, like the `Python_App` sample app.

This works as long as both follow the API.

> **Remember this:** A microservice does one job and talks to the others only through its API.

---

### 3. The benefits of microservices

The video shows three benefits with slides. The study guide adds two more. AWS's own [microservices page](https://aws.amazon.com/microservices/) lists six.

| Benefit | Plain meaning | Who gains |
|:---|:---|:---|
| Resilience | One broken service does not crash the others. | The users |
| Flexible scaling | You add copies of only the busy service. | The operations team and the budget |
| Easy deployment | You replace one service without touching the rest. | The developers |
| Technology freedom | Each service can use its own language. | The developers |
| Agility | Small teams work and release in parallel. | The business |
| Reusable code (from AWS, not the course) | A service built for one job can serve other applications too. | The whole company |

#### Benefit 1: resilience

Suppose the reporting service crashes. In the monolith, this might take down the whole application. With microservices, only reports stop. Agents can still open the web interface, look up customers in the CRM, and save changes to the database.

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

This only works if the web interface is written to cope with a failed call. For example, it shows "Reports are unavailable right now" instead of an error page.

#### Benefit 2: flexible scaling

Suppose agents complain that the CRM is slow on Monday mornings. You run three copies of the CRM service and spread the requests across them. This is *horizontal scaling*. The reporting service stays at one copy because it is not busy.

Later in the month, managers run heavy end-of-month reports. Now you add copies of the reporting service and remove the extra CRM copies. You only pay for the computing power each service needs at that moment.

```mermaid
flowchart LR
    WEB["Web interface"] --> CRM1["CRM copy 1"]
    WEB --> CRM2["CRM copy 2"]
    WEB --> CRM3["CRM copy 3"]
    WEB --> REP["Reporting<br/>one copy"]
    classDef svc fill:#1f6feb,stroke:#58a6ff,color:#ffffff
    class CRM1,CRM2,CRM3 svc
```

Amazon ECS does this kind of scaling for you in later lessons. You will set how many copies of each service should run.

#### Benefit 3: easy deployment

A developer builds version 2 of the CRM service. The steps are:

1. The developer starts CRM version 2 next to CRM version 1. Both follow the same API.
2. The web interface sends some requests to version 2. The team checks that version 2 works.
3. The team sends all requests to version 2.
4. The team stops CRM version 1.

Only the CRM code changed. The web interface, the reporting service, and the database needed no new code, no new tests, and no redeploy.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Web as Web interface
    participant V1 as CRM version 1
    participant V2 as CRM version 2
    Dev->>V2: Start version 2 next to version 1
    Web->>V1: Most requests still go here
    Web->>V2: Some requests go to version 2
    Dev->>Web: Version 2 works, send all requests there
    Web->>V2: All requests
    Dev->>V1: Stop version 1
```

#### Benefits 4 and 5: technology freedom and agility

The course says three or four developers can each pick the language that suits them. Each developer, or each small team, owns one service. They can build, test, and release that service without waiting for the others. This is why companies with many teams like microservices.

> **Remember this:** Microservices let you fix, scale, and update one part without touching the rest.

---

### 4. The costs the course does not mention

The course only covers the benefits. In a real project, you also pay a price. AWS itself says that "monolithic architecture or alternative approaches may be more appropriate in some cases" ([Implementing Microservices on AWS](https://docs.aws.amazon.com/whitepapers/latest/microservices-on-aws/microservices-on-aws.html)).

#### What gets harder

| Cost | Example in the customer service app |
|:---|:---|
| Network calls | The web interface now calls the CRM over the network. Each call takes longer and can time out. |
| Harder debugging | One slow page might involve the web interface, the CRM, and the reporting service. You must trace the request across all three. |
| More to run | You deploy, monitor, and secure three programs instead of one. |
| Data split across services | A task that updates the CRM and the reports must handle the case where one update works and the other fails. |

#### Why each service should own its data

The course slides show all services sharing one database. In practice, this ties them back together. For example, the reporting team renames a column in the shared table. The CRM service breaks, even though nobody touched its code.

AWS's whitepaper says each microservice should keep its own data, and other services should ask for it through the API. The trade-off is that data can be briefly out of date between services. AWS calls this *eventual consistency* and says it is often more practical than instant updates everywhere.

#### Monolith or microservices: when to use each

| Approach | Strengths | Use it when |
|:---|:---|:---|
| Monolith | Simple to build, test, deploy, and debug. One program to run. | The application is small, one team owns it, or the product is new and still changing. |
| Microservices | Failures stay contained. Parts scale and ship independently. Teams work in parallel. | Different parts have very different load, several teams work on the application, or parts must be released often and independently. |

> **Remember this:** Microservices trade one big problem (a tangled program) for many small ones (a network of programs). Make that trade only when you need it.

---

### 5. Microservices in the cloud

#### Why the cloud helps

The course says many companies move to microservices at the same time as they move to the cloud. If you build microservices in your own data centre, you must also build the platform that starts, stops, and scales them. Cloud providers already offer that platform. That means less platform work for your team.

#### How AWS defines microservices

AWS describes microservices as an architectural approach to building software. In AWS's words, "an application is built as independent components that run each application process as a service," and "each service performs a single function" ([AWS: What are microservices?](https://aws.amazon.com/microservices/)). The course slide sums this up as:

- An architectural approach to software development.
- Software made of small, independent services.
- Services that communicate over well-defined APIs.
- Applications that are easier to scale and faster to develop.

#### Where microservices run on AWS

| AWS service | What runs | Use it when |
|:---|:---|:---|
| Amazon ECS (with EC2 or Fargate) | Each microservice runs as one or more containers. ECS starts, stops, and restarts them for you. | The service runs all the time, such as a web API, or needs full control of its runtime. This is what this course teaches. |
| AWS Lambda | Each microservice runs as a function that starts when a request or event arrives. | The service runs in short bursts, such as resizing an uploaded image, and you want no servers at all. |

The difference between ECS on EC2 and ECS on Fargate comes later in the course.

#### Other clouds

| Cloud | Main container service | Notes |
|:---|:---|:---|
| AWS | Amazon ECS, and Amazon EKS for Kubernetes | ECS is AWS's own orchestrator. EKS runs Kubernetes. |
| Google Cloud | Google Kubernetes Engine (GKE) | Kubernetes grew out of Google's internal Borg system. |
| Microsoft Azure | Azure Kubernetes Service (AKS), Azure Container Apps | Both run containers for you. |

All three package microservices as containers, usually built with Docker. [My Docker overview notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/01_01_DockerOverview.md) cover what Docker is.

#### A real microservices app you already know

The example voting app from my Docker Compose notes is a small microservices application. Five services work together, in three different languages:

![The example voting app: a Python vote service, a .NET worker, a Node.js result service, Redis, and a Postgres database](../images/04-voting-app-architecture.png)

| Service | Language or product | Job |
|:---|:---|:---|
| `vote` | Python | Shows the voting page and saves each vote to Redis. |
| `redis` | Redis | Holds new votes in a queue. |
| `worker` | .NET | Moves votes from Redis into the database. |
| `db` | PostgreSQL | Stores the vote totals. |
| `result` | Node.js | Shows the live results page. |

[The voting app in my Docker Compose notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/05_DockerCompose/01_Introduction.md) shows how Docker Compose runs all five on one machine. Later in this course, ECS does the same job on AWS.

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "Microservices means the code is tiny." | "Micro" means each service has one focused job. The service can still have thousands of lines of code. |
| "If one microservice fails, nothing breaks at all." | Only that feature stops, and only if the other services handle the failed call well. Poor error handling can still spread the failure. |
| "All microservices must use the same language." | They only need to follow the same API. The voting app uses Python, .NET, and Node.js together. |
| "Microservices are always better than a monolith." | They add network calls, harder debugging, and more to run. A small app is often better as a monolith. |
| "Microservices can all share one database." | That ties them back together. Each service should own its data and share it through its API. |
| "Horizontal scaling means a bigger server." | That is vertical scaling. Horizontal scaling adds more copies of the program. |

---

### Test yourself

<details>
<summary>1. The reporting service in a microservices app crashes. What can support agents still do?</summary>

They can still use the web interface, look up and update customers in the CRM, and save records. Only reporting is unavailable until the service is fixed.
</details>

<details>
<summary>2. The CRM part of an application is slow, but reporting is fine. How does microservices scaling differ from monolith scaling here?</summary>

With microservices, you add more copies of only the CRM service. With a monolith, you must add copies of the whole application, including the reporting code that did not need it.
</details>

<details>
<summary>3. Why can the CRM service be written in .NET while the reporting service is written in Python?</summary>

The services only talk through the API, using HTTP requests and JSON answers. Neither service needs to know what language the other one uses.
</details>

<details>
<summary>4. Name two costs of microservices that a monolith does not have.</summary>

Any two of these: calls between services go over the network, so they are slower and can fail; debugging means tracing a request across several services; there are more programs to deploy, monitor, and secure; and data is split across services.
</details>

---

### Practical notes

#### Cost

- On AWS, each running service costs money. Ten small services can cost more than one monolith, because each needs its own minimum CPU and memory.
- Flexible scaling saves money only if you actually scale down when demand drops. ECS can do this automatically, which later lessons cover.

#### Design

- Split by business job, such as "customers" or "billing," not by technical layer, such as "all database code."
- Keep each API stable. If you must change it, add a new version instead of breaking the old one, because other services depend on it.
- Make every service cope with a failed call to another service, for example with a timeout and a friendly message.

#### Real-world pitfalls

- Teams often split an application too early, before they know which parts change together. Splitting a working monolith later is common and fine.
- A "distributed monolith" is a set of services that must all be deployed together. It has the costs of microservices with none of the benefits.

---

### Recap

- A monolith is one big program, so it breaks, scales, and ships as one piece.
- Microservices are small programs with one job each, talking through an API.
- An API is an agreed set of requests and answers, so each service can use any language.
- Resilience: one failed service stops only its own feature.
- Flexible scaling: add copies of only the busy service.
- Easy deployment: replace one service without touching the others.
- Microservices cost more to run, debug, and secure, and each one should own its data.
- On AWS, microservices run in containers on Amazon ECS or as AWS Lambda functions.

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

  The voting page still works, but the results page stops updating. Start the worker again with `docker compose -f docker-compose.images.yml start worker` and watch the results catch up.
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
Horizontal scaling means handling more work by running more copies of a program. It differs from vertical scaling, which moves one copy to a bigger machine.

**Q7. How do microservices make it easier to release a new version of one feature?**
You start the new version of that one service next to the old version, check it works, then remove the old version. No other service needs new code or a redeploy.

**Q8. What are the downsides of microservices?**
Calls between services go over the network, so they are slower and can fail. Debugging is harder, and you have more programs to deploy, monitor, and secure.

**Q9. Should all microservices in an application share one database?**
No. AWS recommends that each microservice keeps its own data and shares it through its API, because a shared database ties the services back together.

**Q10. Where do microservices run on AWS?**
They run as containers on Amazon ECS, which this course teaches, or as functions on AWS Lambda.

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
