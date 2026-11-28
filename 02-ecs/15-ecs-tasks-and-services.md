# Lesson 15 — ECS Tasks and Services

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 2:** ECS &nbsp;·&nbsp; **Completed:** November 28, 2026

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 14: ECS AWSVPC Networks](14-ecs-awsvpc-networks.md) | [Course index](../README.md) | [Lesson 16: Demo: Fargate →](16-fargate-demo.md) |

---

**On this page**

| Section | What it covers |
|:---|:---|
| [Revision summary](#revision-summary) | The whole lesson on one screen |
| [Words to know](#words-to-know) | Every term, in plain words |
| [1. How big should a task be?](#1-how-big-should-a-task-be) | Task size versus container size, reservations and limits, whether to use reservations, right-sizing |
| [2. Which containers belong in one task?](#2-which-containers-belong-in-one-task) | The scaling problem, sidecars, start order, and the four tests |
| [3. One IAM role for each task definition](#3-one-iam-role-for-each-task-definition) | Task roles and least privilege |
| [4. A task versus a service](#4-a-task-versus-a-service) | Standalone tasks, what a service adds, and how it replaces a failed task |
| [5. Tags for cost reports](#5-tags-for-cost-reports) | Propagating tags, managed tags, and reports per team |
| [Common mix-ups](#common-mix-ups) | Wrong ideas beginners often have |
| [Test yourself](#test-yourself) | Four quiz questions |
| [Practical notes](#practical-notes) | Cost, security, and pitfalls |
| [My notes / practice](#my-notes--practice) | Hands-on tasks and cleanup |

---

### Revision summary

#### Task size

- The task size is the CPU and memory for the whole task. Each container inside can also have its own CPU and memory.
- The containers' amounts must fit inside the task size.
- Whatever a task reserves is held on the host, even when the containers sit idle.

| | ECS on EC2 | ECS on Fargate |
|:---|:---|:---|
| Task size | Optional | Required, from fixed CPU and memory pairs |
| What you pay for | The EC2 instances, whether full or empty | Each task's CPU and memory, per second, while it runs |
| Use it when | You want to pack many tasks onto hosts you manage | You want to pay only for what each task asks for |

#### Reservations and limits

| | Reservation | Limit |
|:---|:---|:---|
| What it means | An amount set aside for the task on a host | The most the task or container may use |
| CPU setting | Container `cpu` | Task-level `cpu` |
| Memory setting | Container `memoryReservation` (soft limit) | Container `memory` (hard limit) and task-level `memory` |
| Use it when | The task must always have that amount | A runaway container must not starve its neighbours |

Right-sizing means giving a task what it needs and no more. Load test the app, watch its real use in Amazon CloudWatch, then adjust.

#### Which containers share a task

- Put one main container in each task definition.
- Add a *sidecar*, a small helper container such as a log router, only when one copy is needed next to every main container.
- Containers belong in one task only when they pass four tests. They start and stop together, run on the same host, share resources, and share data volumes.
- Inside one task, `dependsOn` sets the start order. If an *essential* container stops, ECS stops the whole task.

#### Task versus service

| | Standalone task | ECS service |
|:---|:---|:---|
| How long it runs | Until it ends or someone stops it | Kept running at the desired count |
| A task fails | Nothing replaces it | The service starts a new one |
| Load balancer | ECS does not register it | ECS registers each task in a target group |
| Scaling | You start more by hand | Service Auto Scaling adds and removes tasks |
| Use it when | A one-off or batch job | A web app or API that must stay up |

Services should use `awsvpc` network mode, so each task gets its own elastic network interface (ENI) and security groups ([Lesson 14](14-ecs-awsvpc-networks.md)).

#### Roles and tags

- Give each task definition its own task role, an IAM role with only the permissions its containers need.
- A service can copy its own tags, or its task definition's tags, onto every task it starts (`propagateTags`).
- Activate those tags as cost allocation tags in the AWS Billing and Cost Management console. Then reports can show vCPU-hours and GB-hours per team or app.

#### When to use each choice

| Choice | Use it when | Example |
|:---|:---|:---|
| Separate task definitions | Parts of the app scale on their own | nginx front end and a .NET API |
| A sidecar in the same task | Every main container needs its own helper | A Fluent Bit log router next to the API |
| A standalone task | The work runs once and ends | A database migration |
| A service | The app must stay up and scale | A shop's public website |
| `memoryReservation` with a higher `memory` | The app usually needs little but sometimes bursts | An API at 300 MiB that spikes to 700 MiB |
| `memory` alone | A memory leak must never touch other tasks | A third-party image you cannot fix |

#### Key takeaways

- **A teammate wants more nginx copies but no more API copies:** Put nginx and the API in separate task definitions. Give each one its own service.
- **The Fargate bill is high but CPU graphs show 10% use:** The tasks are oversized. Pick a smaller CPU and memory pair after a load test.
- **Finance asks how much the checkout team spends on containers:** Tag the services, set `propagateTags`, and activate the tags in the Billing console.

---

### Words to know

| Term | Plain meaning |
|:---|:---|
| Task definition | The recipe for a task: images, CPU, memory, ports, roles ([Lesson 11](11-launch-web-server-as-a-task.md)). |
| Task | One running copy of a task definition. |
| Task size | The task-level `cpu` and `memory` values: the total for all containers in the task. |
| CPU units | ECS's way to count CPU. 1,024 units equal 1 vCPU, one virtual processor thread. |
| Reservation | An amount of CPU or memory set aside for a task on a host, used or not. |
| Limit | The most CPU or memory a task or container may use. |
| Right-sizing | Giving a task just the CPU and memory it needs, found by measuring. |
| Load test | Sending a realistic amount of fake traffic to an app to see what it needs. |
| Sidecar | A small helper container that runs next to a main container in the same task. |
| Essential container | A container that the task cannot live without. If it stops, ECS stops the task. |
| `dependsOn` | A container setting that makes one container wait for another before it starts. |
| Task role | An IAM role that the containers in a task use to call AWS services, such as Amazon S3. |
| Least privilege | Giving each thing only the permissions it needs, and nothing more. |
| Standalone task | A task you start once with **Run task**, or on a timetable as a scheduled task. Nothing watches or replaces it. |
| Service | An ECS feature that keeps a set number of tasks running and replaces failed ones. |
| Desired count | How many tasks a service should keep running. |
| Tag | A key and value label on an AWS resource, such as `team=checkout`. |
| Cost allocation tag | A tag you activate in the Billing console so that cost reports can group by it. |

---

### 1. How big should a task be?

Imagine you run an online shop called `WebShop`. It has an nginx front end and a .NET API, `MyWebApi`, from [my Docker sample apps](https://github.com/nirajp82/DockerAndKubernetes/blob/main/04_DockerImage/04_03_Docker_CreateImage.md). Before ECS can run either one, you must answer one question: how much CPU and memory does each task get? That answer needs three things:

- The size of the whole task.
- The size of each container inside it.
- A measurement of what the app really uses.

#### Task size and container size

The task size's job is to set the total for the whole task. You set it with the task-level `cpu` and `memory` fields.

A container size's job is to split that total between the containers. You set it with the `cpu`, `memory`, and `memoryReservation` fields inside each container definition.

**Important:** These are two different settings at two levels. The containers' amounts added together must fit inside the task size.

| Level | Example for the `MyWebApi` task |
|:---|:---|
| Task | 512 CPU units (0.5 vCPU) and 1,024 MiB |
| `webapi` container | 384 CPU units and 768 MiB |
| `log-router` sidecar | 128 CPU units and 256 MiB |

#### EC2 versus Fargate

On EC2, the task size is optional. If you leave it out, ECS adds up the container amounts instead. You pay for the EC2 instances, so a small task wastes space on a host, not money directly.

On Fargate, the task size is required. It must be one of the fixed pairs shown in [Lesson 11](11-launch-web-server-as-a-task.md#ec2-versus-fargate-for-these-settings). Fargate bills for that CPU and memory, per second, with a one-minute minimum, for as long as the task runs.

For example, in `us-east-1` (Linux, x86), Fargate costs about $0.04048 per vCPU-hour and $0.004445 per GB-hour:

| Task size | Cost for 24 hours |
|:---|:---|
| 1 vCPU, 2 GB | About $1.19 |
| 2 vCPU, 4 GB | About $2.37 |

If the app only ever needs the smaller size, the larger one doubles the bill for nothing.

#### Reservations and limits

A reservation's job is to guarantee an amount. A limit's job is to cap it. They are easy to mix up, so here is each one alone.

**A reservation** is like booking a table at a restaurant. The restaurant holds the table for you all evening. If you do not come, the table sits empty, and other guests cannot use it. In the same way, ECS counts a task's reservation as taken on the host, even when the containers use less.

**A limit** is like a credit card limit. You can spend up to it, but the card refuses anything above it.

How each setting behaves:

| Setting | Kind | What happens at the edge |
|:---|:---|:---|
| Container `cpu` | Reservation | On Linux, the container may use spare CPU above it. When CPU is busy, it still gets at least its share. |
| Task-level `cpu` | Limit | The task can never use more, even if the host is idle. |
| Container `memoryReservation` | Reservation (soft limit) | The container may use more while the host has free memory. |
| Container `memory` | Limit (hard limit) | The container is killed if it goes above it. |

[Lesson 11](11-launch-web-server-as-a-task.md#memory-hard-limit-and-soft-limit) covers the two memory limits in detail. On EC2, each container must set `memory`, `memoryReservation`, or both, unless the task sets a task-level `memory`.

#### Whether to use reservations

A reservation is a trade-off. Set it too high, and host space sits idle. Set it too low, and ECS packs too many tasks onto a host, so they fight over CPU and memory when traffic peaks. Set each reservation near the normal use you measured in a load test.

| Choice | Use it when |
|:---|:---|
| Task size only, no container values | The task has one main container, or runs on Fargate. The containers share the task's pool freely. |
| Container `cpu` | A sidecar and the main container compete for CPU. The reservation keeps the main container's share under load. |
| `memoryReservation` with a higher `memory` | The app usually needs little but sometimes bursts. ECS reserves only the lower number, so more tasks fit on each EC2 host. |
| `memory` alone | A memory leak must never touch other tasks. ECS reserves the full amount and kills the container above it. |

#### Let's follow what happens when ECS places a task on EC2

You run one `MyWebApi` task in the `ECSDemo` cluster. Each host is a `t3.medium` with 2,048 CPU units and about 3,900 MiB that ECS can use.

1. **ECS** reads the task definition. The task reserves 512 CPU units and 1,024 MiB.
2. **ECS** checks each container instance's free amounts. Host A already runs three such tasks, so 512 units and about 800 MiB remain.
3. **ECS** skips Host A, because 800 MiB is less than 1,024 MiB. Memory decides here, not CPU.
4. **ECS** places the task on Host B and subtracts 512 units and 1,024 MiB from Host B's free amounts.
5. **The containers** start. Even if `webapi` uses only 300 MiB, Host B keeps the full 1,024 MiB marked as taken.

If no host has room, the task waits in `PROVISIONING` or fails to place. Oversized reservations make this happen sooner.

#### Right-sizing

Right-sizing's job is to find the smallest size that still runs the app well. Guessing does not work, so measure:

1. **You** start the task with a generous size.
2. **You** run a load test, such as 200 requests per second against the API.
3. **Amazon CloudWatch** records the real CPU and memory use. CloudWatch Container Insights shows it per task and per container.
4. **You** set the size a little above the busiest point you saw, then test again.

AWS Compute Optimizer can also suggest sizes for ECS services on Fargate. The [Amazon ECS best practices guide](https://docs.aws.amazon.com/AmazonECS/latest/bestpracticesguide/intro.html) explains how to size tasks in more depth.

---

### 2. Which containers belong in one task?

A task definition can hold up to 10 containers. That does not mean it should.

#### The scaling problem

Say you put nginx and `MyWebApi` in one `WebShop` task definition, as in [Lesson 14](14-ecs-awsvpc-networks.md#a-task-with-several-containers). You can even make the API start first. That looks tidy, until traffic grows.

Let's follow what happens on a busy day:

1. **The front end** gets heavy traffic. nginx needs three more copies. The API is fine with the copies it has.
2. **You** ask ECS for three more `WebShop` tasks.
3. **ECS** starts three tasks. Each one holds nginx and the API, because a task always starts every container in its task definition.
4. **You** now pay for three API copies you did not need, and their CPU and memory reservations fill your hosts.

The fix is to split them. nginx gets the `WebFrontEnd` task definition. The API gets the `WebApi` task definition. Each one can then scale on its own.

This works like Docker Compose, where each service in `compose.yaml` scales on its own ([Docker Compose in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/05_DockerCompose/01_Introduction.md)):

| Docker Compose | ECS | Use it when |
|:---|:---|:---|
| One service in `compose.yaml` | One task definition with its own ECS service | The part scales or deploys on its own |
| Two containers that must sit together | One task definition with a sidecar | One helper is needed per main container |

#### What a sidecar is

A sidecar's job is to help one main container. Common examples are a log router such as Fluent Bit, a monitoring agent, or a proxy such as Envoy.

Think of a motorcycle sidecar. It goes wherever the motorcycle goes, and one is fitted to each motorcycle.

A log router belongs with the API, because every API copy needs one. When ECS starts a fourth API task, the fourth log router comes with it.

#### The four tests

Put containers in the same task definition only when all four are true:

1. **They share a lifecycle.** They start and stop together.
2. **They must run on the same host.** For example, one container calls the other on a `localhost` port.
3. **They share resources,** such as the task's CPU and memory.
4. **They share data volumes,** such as a folder of log files.

If any test fails, use separate task definitions.

**Important:** A database never belongs in the same task as the web app. The web app scales up and down. The database must keep one steady copy and its data.

#### Start order and essential containers

Inside one task, two container settings control how the containers start and stop together. This is the `WebApi` task definition, saved as `C:\ecs-practice\webapi.json`:

```jsonc
{
  "family": "WebApi",                       // the task definition's name
  "networkMode": "awsvpc",                  // one ENI for the task (Lesson 14)
  "requiresCompatibilities": ["FARGATE"],   // run on Fargate
  "cpu": "512",                             // task size: 0.5 vCPU in total
  "memory": "1024",                         // task size: 1 GB in total
  "taskRoleArn": "arn:aws:iam::123456789012:role/WebApiTaskRole", // your code's permissions (section 3)
  "executionRoleArn": "arn:aws:iam::123456789012:role/ecsTaskExecutionRole", // lets ECS pull the private image
  "containerDefinitions": [
    {
      "name": "log-router",                 // the sidecar
      "image": "public.ecr.aws/aws-observability/aws-for-fluent-bit:stable",
      "essential": true,                    // if the log router dies, stop the task
      "cpu": 128, "memoryReservation": 256, // its share of the task size
      "firelensConfiguration": { "type": "fluentbit" } // it receives the app's logs
    },
    {
      "name": "webapi",                     // the main container
      "image": "123456789012.dkr.ecr.us-west-2.amazonaws.com/mywebapi:1.0",
      "essential": true,                    // if the API dies, stop the task
      "cpu": 384, "memoryReservation": 768, // the rest of the task size
      "portMappings": [ { "containerPort": 8080 } ],
      "dependsOn": [
        { "containerName": "log-router", "condition": "START" } // wait for the log router
      ],
      "logConfiguration": { "logDriver": "awsfirelens" } // send output to the log router
    }
  ]
}
```

`dependsOn` makes one container wait for another. Its `condition` says what to wait for:

| Condition | The container waits until the other one has |
|:---|:---|
| `START` | Started |
| `HEALTHY` | Passed its container health check |
| `COMPLETE` | Finished and exited, with any exit code |
| `SUCCESS` | Finished and exited with code 0 |

`essential` says whether the task can live without a container. If an essential container stops, ECS stops every other container in the task. If a non-essential container stops, the others keep running. Every task needs at least one essential container, and a container is essential unless you set `false`.

**Important:** When a task stops for any reason, all its containers stop with it. That is why containers in one task must share a lifecycle.

---

### 3. One IAM role for each task definition

A task role's job is to give the containers in a task permission to call AWS services. Without one, the code cannot reach Amazon S3 or Amazon DynamoDB at all.

Splitting `WebShop` into two task definitions also lets each part have its own role:

| Task definition | Task role | Allows |
|:---|:---|:---|
| `WebFrontEnd` | `WebFrontEndTaskRole` | Write files to one Amazon S3 bucket |
| `WebApi` | `WebApiTaskRole` | Read and write one Amazon DynamoDB table |

This follows *least privilege*. If someone breaks into the nginx container, they can write to that one S3 bucket, but they cannot touch the orders table.

Think of hotel key cards. Each guest's card opens only their own room, not every room in the building.

**Important:** All containers in one task share its task role. A sidecar gets the same permissions as the main container. If a container needs different permissions, it needs its own task definition.

Do not confuse the task role with the *task execution role*. The ECS agent uses the execution role to pull images and send logs, as [Lesson 11](11-launch-web-server-as-a-task.md#words-to-know) explains. Your own code never uses it.

---

### 4. A task versus a service

A task and a service are easy to mix up. A task is one running copy. A service is a supervisor that keeps the right number of copies running.

#### A standalone task

In [Lesson 11](11-launch-web-server-as-a-task.md#3-run-the-task-on-the-cluster), you started two `WebServers` tasks with **Run task**. Those are standalone tasks. They ran, and that was all:

- Nothing kept the count at two.
- Nothing restarted a task that crashed.
- Nothing added tasks when traffic grew.
- Nothing put them behind a load balancer.

Standalone tasks suit work that runs once and ends, such as a database migration. To run one on a timetable, such as a nightly report, use a *scheduled task*. Amazon EventBridge Scheduler starts the task at the times you set, and nothing keeps it running afterwards.

#### An ECS service

A service's job is to keep a set number of tasks running from one task definition, for as long as you want. Think of a shop manager who keeps five tills staffed. When a cashier goes home sick, the manager calls in a replacement.

| A service can | How |
|:---|:---|
| Keep a count | You set a *desired count*, such as 3, and the service holds it there |
| Replace failed tasks | When a task stops, the service starts a new one |
| Use a load balancer | It registers each new task in an Elastic Load Balancing (ELB) target group, and removes stopped ones |
| Scale | Service Auto Scaling changes the desired count based on CPU use or requests |
| Tag tasks | It copies tags onto every task it starts (section 5) |

AWS recommends `awsvpc` network mode for services. Each task then gets its own ENI and its own security groups, as [Lesson 14](14-ecs-awsvpc-networks.md) explains.

#### Let's follow what happens when a task fails

The `WebApi` service has a desired count of 3, behind an Application Load Balancer (ALB).

1. **The `webapi` container** in task 2 crashes with an out-of-memory error.
2. **ECS** sees that an essential container stopped, so it stops task 2.
3. **ECS** removes task 2's IP address from the ALB's target group. The ALB now sends requests to tasks 1 and 3 only.
4. **The service scheduler**, the part of ECS that runs services, compares the counts. It wants 3 and sees 2.
5. **The service scheduler** starts a new task from the `WebApi` task definition. ECS gives it a new ENI and IP address.
6. **ECS** registers the new task in the target group. Once it passes the ALB's health check, it gets traffic.

With a standalone task, the story ends at step 2.

```mermaid
sequenceDiagram
    participant C as webapi container
    participant E as ECS
    participant S as Service scheduler
    participant A as ALB target group
    C->>E: Crashes (essential container stopped)
    E->>A: Deregister task 2
    E->>S: Running count is 2
    S->>E: Start one task (desired count is 3)
    E->>A: Register the new task
    A->>A: Health check passes, traffic flows
```

**Important:** If a task keeps failing before it reaches `RUNNING`, the scheduler slows down its retries. Check the stopped task's **Stopped reason** instead of waiting.

---

### 5. Tags for cost reports

A tag's job is to label a resource so you can group it later. Each tag is a key and a value, such as `team=checkout` or `env=prod`.

Imagine finance asks: how much do the checkout team's containers cost each month? Tags answer that, in three steps.

#### Step 1: Tag the service and copy tags to tasks

You tag the service or the task definition. Then you tell the service to copy those tags onto every task it starts (this is called *tag propagation*):

| `propagateTags` value | Tasks get the tags of |
|:---|:---|
| `SERVICE` | The service |
| `TASK_DEFINITION` | The task definition |

You can also turn on *ECS managed tags* with `enableECSManagedTags`. ECS then adds `aws:ecs:clusterName` and `aws:ecs:serviceName` to each task for you.

```powershell
# Create the WebApi service with tags that every task inherits
#   --tags                     : the service's own tags
#   --propagate-tags SERVICE   : copy the service's tags onto each task
#   --enable-ecs-managed-tags  : also add the cluster and service names as tags
aws ecs create-service --region us-west-2 --cluster ECSDemo --service-name WebApi `
  --task-definition WebApi --desired-count 2 --launch-type FARGATE `
  --network-configuration "awsvpcConfiguration={subnets=[subnet-0123456789abcdef0],securityGroups=[sg-0aaaaaaaaaaaaaaaa],assignPublicIp=DISABLED}" `
  --tags key=team,value=checkout key=env,value=prod `
  --propagate-tags SERVICE --enable-ecs-managed-tags
```

#### Step 2: Activate the tags for billing

New tag keys do not appear in cost reports by default. In the AWS Billing and Cost Management console, open **Cost allocation tags**, select `team` and `env`, and choose **Activate**. Data appears from that point on, not for earlier months.

#### Step 3: Read the report

In AWS Cost Explorer, group costs by the `team` tag. On Fargate, each task's vCPU-hours and GB-hours show up under its team.

**Important:** On EC2, AWS bills the instances, not the tasks. To split an instance's cost across the tasks on it, turn on *split cost allocation data* for Amazon ECS in the Billing console.

#### Putting it together

The `WebShop` design after this lesson: two task definitions, two services, two roles, one ALB.

```mermaid
flowchart LR
    U["Browser"] --> ALB["Application Load Balancer<br/>(ELB)"]
    subgraph CL["ECS cluster ECSDemo"]
        subgraph S1["Service WebFrontEnd, desired count 4"]
            T1["Task: nginx<br/>role WebFrontEndTaskRole"]
        end
        subgraph S2["Service WebApi, desired count 2"]
            T2["Task: webapi + log-router sidecar<br/>role WebApiTaskRole"]
        end
    end
    ALB --> T1
    T1 --> T2
    T1 -.-> S3["Amazon S3 bucket"]
    T2 -.-> DDB["Amazon DynamoDB table"]
    style ALB fill:#1f4e79,color:#ffffff
    classDef box fill:#1f2937,stroke:#93c5fd,color:#f9fafb
    class U,T1,T2,S3,DDB box
```

Each service scales on its own. Each task can reach only its own AWS resource. Both services tag their tasks with `team=checkout`.

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "The task size and the container sizes are the same setting." | The task size is the total. Container sizes split it, and must fit inside it. |
| "An idle task does not use any host capacity." | ECS counts the task's reservation as taken on the host, whether the containers use it or not. |
| "Putting the whole app in one task definition makes scaling easier." | Every new task starts every container, so you cannot scale one part alone. |
| "A task definition runs once; a service runs forever." | A task definition is only a recipe. A standalone task runs once; a service keeps tasks running. |
| "A sidecar can have its own IAM permissions." | All containers in a task share one task role. |
| "Tagging a service is enough for cost reports." | Tasks need the tags (`propagateTags`), and the tags must be activated in the Billing console. |

---

### Test yourself

<details>
<summary>1. A <code>WebShop</code> task holds nginx and the API. You need four more nginx copies. What goes wrong?</summary>

ECS starts four whole tasks, so four extra API copies start too. You pay for and reserve capacity you do not need. Split nginx and the API into separate task definitions and services.
</details>

<details>
<summary>2. A container sets <code>cpu</code> to 256 on an EC2 host. Can it ever use more than 256 CPU units?</summary>

Yes. On Linux, container `cpu` is a reservation. The container may use spare CPU above it. Only the task-level `cpu` is a hard ceiling.
</details>

<details>
<summary>3. A standalone task crashes at 3 a.m. What happens, and what would a service have done?</summary>

Nothing replaces the standalone task, so the app stays down. A service would see that its running count is below the desired count and start a new task.
</details>

<details>
<summary>4. When does a container belong in the same task as another?</summary>

When they share a lifecycle, must run on the same host (for example, they talk over `localhost`), share resources, and share data volumes. A log router sidecar is the common case.
</details>

You should be able to explain these without looking:

1. The difference between a reservation and a limit, with one CPU and one memory example.
2. Why separate task definitions let each part of an app scale and have its own permissions.
3. Four things a service does that a standalone task does not.

---

### Practical notes

#### Cost

- On Fargate, you pay for the task size you choose, not what the containers use. Oversizing raises the bill directly.
- On EC2, oversized reservations fill hosts early. The Auto Scaling group then adds instances you pay for.
- Re-check task sizes after big releases. Memory use often grows over time.

#### Security

- Give every task definition its own task role with only the actions and resources it needs.
- Keep sidecars small and trusted. They share the main container's role and network.

#### Real-world pitfalls

- A memory hard limit set too low causes repeated out-of-memory kills. The service keeps replacing the tasks, so the app looks up but keeps restarting.
- Cost allocation tags only count from the day you activate them. Activate them before you need the report.
- A `dependsOn` with `HEALTHY` needs a container health check in the task definition, or the task never starts.

---

## My notes / practice

These tasks use the `ECSDemo` cluster from [Lesson 10](10-create-an-ecs-cluster.md) in `us-west-2`, and the `awsvpc` revision of `WebServers` and the `WebTaskSG` security group from [Lesson 14](14-ecs-awsvpc-networks.md#my-notes--practice). Recreate the security group if you deleted it. Replace every `sg-` and `subnet-` value with your own.

**Warning:** If the cluster has zero hosts, these tasks start EC2 instances that bill by the hour. Two `t3.medium` hosts cost about $2 per day together.

- [ ] **Read a task's sizes.** In ECS, open the `WebServers` task definition, latest revision. Find the task size and each container's CPU and memory. Note which values are reservations and which are limits.
- [ ] **Watch a standalone task stay stopped.** Run one `WebServers` task, then stop it. Confirm that nothing starts a new one.

  ```powershell
  # Run one standalone WebServers task in awsvpc mode
  aws ecs run-task --region us-west-2 --cluster ECSDemo --task-definition WebServers --count 1 `
    --capacity-provider-strategy capacityProvider=Infra-ECS-Cluster-ECSDemo-a1b2c3d4-AsgCapacityProvider-EXAMPLE,weight=1 `
    --network-configuration "awsvpcConfiguration={subnets=[subnet-0123456789abcdef0],securityGroups=[sg-0aaaaaaaaaaaaaaaa],assignPublicIp=DISABLED}"
  # Stop it (use the task ID from the output), then list tasks: the list is empty
  aws ecs stop-task --region us-west-2 --cluster ECSDemo --task 0a1b2c3d4e5f60789abcdef012345678
  aws ecs list-tasks --region us-west-2 --cluster ECSDemo
  ```
- [ ] **Watch a service replace a task.** Create a tagged service with a desired count of 1. Stop its task and watch a new one start.

  ```powershell
  # Create a service that keeps one WebServers task running and tags it
  #   --desired-count 1        : the service holds one task
  #   --propagate-tags SERVICE : the task gets the service's tags
  aws ecs create-service --region us-west-2 --cluster ECSDemo --service-name WebServersSvc `
    --task-definition WebServers --desired-count 1 `
    --capacity-provider-strategy capacityProvider=Infra-ECS-Cluster-ECSDemo-a1b2c3d4-AsgCapacityProvider-EXAMPLE,weight=1 `
    --network-configuration "awsvpcConfiguration={subnets=[subnet-0123456789abcdef0],securityGroups=[sg-0aaaaaaaaaaaaaaaa],assignPublicIp=DISABLED}" `
    --tags key=team,value=practice --propagate-tags SERVICE --enable-ecs-managed-tags
  # List the service's task, stop it, wait a minute, then list again: a new task ID appears
  aws ecs list-tasks --region us-west-2 --cluster ECSDemo --service-name WebServersSvc
  aws ecs stop-task --region us-west-2 --cluster ECSDemo --task 1b2c3d4e5f60789abcdef0123456789a
  aws ecs list-tasks --region us-west-2 --cluster ECSDemo --service-name WebServersSvc
  ```
- [ ] **Check the tags.** Open the new task's **Tags** tab. Confirm `team=practice`, `aws:ecs:clusterName`, and `aws:ecs:serviceName`.
- [ ] **Clean up:**
  1. In ECS, `ECSDemo`, **Services** tab, select `WebServersSvc` and choose **Delete service**. Force delete if asked. ECS stops its task.
  2. In EC2, **Auto Scaling groups**, set desired capacity to 0 so the hosts terminate.
  3. If you are not continuing today, delete the cluster and the network stack as in [Lesson 10](10-create-an-ecs-cluster.md#my-notes--practice).

  ```powershell
  # The same cleanup with the CLI
  #   --force : delete the service without first scaling it to 0 tasks
  aws ecs delete-service --region us-west-2 --cluster ECSDemo --service WebServersSvc --force
  $asg = "Infra-ECS-Cluster-ECSDemo-a1b2c3d4-ECSAutoScalingGroup-EXAMPLE"   # your group name
  aws autoscaling update-auto-scaling-group --region us-west-2 --auto-scaling-group-name $asg `
    --min-size 0 --desired-capacity 0                                         # terminate all hosts
  ```

---

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 14: ECS AWSVPC Networks](14-ecs-awsvpc-networks.md) | [Course index](../README.md) | [Lesson 16: Demo: Fargate →](16-fargate-demo.md) |
