# Lesson 14 — ECS AWSVPC Networks

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 2:** ECS &nbsp;·&nbsp; **Completed:** November 27, 2026

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 13: ECS Bridge Networks](13-ecs-bridge-networks.md) | [Course index](../README.md) | [Lesson 15: ECS Tasks and Services →](15-ecs-tasks-and-services.md) |

---

**On this page**

| Section | What it covers |
|:---|:---|
| [Revision summary](#revision-summary) | The whole lesson on one screen |
| [Words to know](#words-to-know) | Every term, in plain words |
| [1. One ENI for every task](#1-one-eni-for-every-task) | The host's ENI, each task's ENI, a security group per task, and tasks with several containers |
| [2. Traffic goes straight to the task](#2-traffic-goes-straight-to-the-task) | No port mapping, `ip` target groups, and why latency drops |
| [3. The two limits: ENIs and IP addresses](#3-the-two-limits-enis-and-ip-addresses) | ENIs per instance type, subnet addresses, and ENI trunking |
| [4. How awsvpc tasks reach the internet](#4-how-awsvpc-tasks-reach-the-internet) | NAT gateway on EC2, public IP or NAT on Fargate |
| [5. Bridge mode versus awsvpc mode](#5-bridge-mode-versus-awsvpc-mode) | The two modes side by side |
| [Common mix-ups](#common-mix-ups) | Wrong ideas beginners often have |
| [Test yourself](#test-yourself) | Four quiz questions |
| [Practical notes](#practical-notes) | Cost, limits, security, and pitfalls |
| [My notes / practice](#my-notes--practice) | Hands-on tasks and cleanup |

---

### Revision summary

**Why it matters:** In `bridge` mode, every container on a host shares one IP address and one security group. `awsvpc` mode gives each task its own elastic network interface (ENI), private IP address, and security groups.

#### How awsvpc mode works

- ECS creates an elastic network interface (ENI) for each task and attaches it to the host. The ENI holds the task's own private IP address from the subnet.
- The host keeps its own primary ENI for its own processes, such as the ECS agent.
- Every task can listen on the same port, such as 80, because each task has a different IP address. No port mapping is needed.
- Each task's ENI can have its own security groups, up to 5 per task.
- ECS manages the task ENI. You cannot detach or change it yourself. It is deleted when the task stops.
- All containers in one task share that one ENI and IP address. Each container must listen on a different port, and the port decides which container gets a request. Containers in the same task reach each other on `localhost`.

#### Bridge mode versus awsvpc mode

| | `bridge` mode | `awsvpc` mode |
|:---|:---|:---|
| IP address | The host's, shared by all containers | One per task, from the subnet |
| Security groups | The host's, shared by all containers | Per task |
| Port mapping | Needed, static or dynamic | Not needed |
| Load balancer target type | `instance` | `ip` |
| Software hop on the host | The Docker bridge | None, so lower latency |
| Launch types | EC2 only | EC2 and Fargate |
| Use it when | You need many small tasks per host and they can share security group rules | Tasks need their own security groups, or run on Fargate |

#### The two limits

| Limit | What it means | How to plan for it |
|:---|:---|:---|
| ENIs per host | Each instance type allows a fixed number of ENIs, and the host's own ENI uses one. A `t3.medium` or `m5.large` allows 3, so it runs only 2 `awsvpc` tasks. | Pick a larger instance type, or turn on ENI trunking |
| IP addresses per subnet | Every task uses one address from its subnet. AWS reserves 5 addresses in every subnet, so a `/24` has 251 usable addresses. | Size subnets for the most tasks you expect |

ENI trunking raises the task count on supported instance types, for example from 2 to 10 on a `c5.large` or `m5.large`. Turn it on with the `awsvpcTrunking` account setting. The `t3` family does not support it.

#### Internet access

| Launch type | How the task reaches the internet | Who pulls the image |
|:---|:---|:---|
| EC2 | Private subnet with a NAT gateway. Task ENIs never get public IPs. | The host, through its own ENI |
| Fargate | A public IP in a public subnet, or a private subnet with a NAT gateway | The task, through its own ENI |

VPC endpoints are the private alternative to a NAT gateway.

#### When to use each choice

| Choice | Use it when | Example |
|:---|:---|:---|
| `awsvpc` mode | Tasks need their own security groups, or run on Fargate | A payments API that only the web tier may call |
| `bridge` mode with dynamic ports | You pack many small tasks onto few hosts and ENIs are scarce | Twenty small workers on one `t3.medium` |
| ENI trunking | You run `awsvpc` tasks on EC2 and hit the ENI limit | Ten tasks on one `m5.large` |
| Public IP on a Fargate task | A quick test with no NAT gateway | A demo task in a public subnet |
| NAT gateway | Tasks sit in private subnets and need the internet | Production tasks pulling images from Docker Hub |

#### Key takeaways

- **A security reviewer wants the admin container reachable only from the office:** Use `awsvpc` mode and give the admin task its own security group.
- **A third awsvpc task stays PENDING on a host that has free CPU and memory:** The host has run out of ENIs. Use a larger instance type, turn on ENI trunking, or add hosts.
- **A load balancer target group for awsvpc tasks is empty:** It was created with target type `instance`. Recreate it with target type `ip`.

---

### Words to know

| Term | Plain meaning |
|:---|:---|
| Network mode | A task definition setting that says how its containers connect to the network: `bridge`, `awsvpc`, `host`, or `none`. |
| `awsvpc` mode | Each task gets its own ENI, with its own private IP address in the Virtual Private Cloud (VPC) and its own security groups. |
| `bridge` mode | Containers share the host's ENI and reach the network through Docker's bridge and port mapping ([Lesson 13](13-ecs-bridge-networks.md)). |
| Elastic network interface (ENI) | A VPC component that an EC2 instance or a task uses to send and receive traffic. It holds a private IP address, and security groups attach to it. |
| Primary ENI | The ENI an EC2 instance gets at launch. The host's own processes use it. |
| Task ENI | An extra ENI that ECS creates for one `awsvpc` task and deletes when the task stops. |
| Network namespace | A Linux feature that gives a group of processes its own network stack: its own interfaces, addresses, ports, and `localhost`. |
| Security group | A set of rules attached to an ENI that says which traffic may come in and go out. It acts as a virtual firewall. |
| Target group | The list of places an Application Load Balancer (ALB) sends traffic to. |
| Target type `ip` | A target group whose entries are IP addresses, such as task ENIs. `awsvpc` tasks need this type. |
| Latency | The delay before data arrives. Every extra step on the path adds a little. |
| ENI trunking | An ECS feature that lets many task ENIs share one special "trunk" ENI, so a host can run more `awsvpc` tasks. |
| CIDR block | The range of IP addresses a VPC or subnet owns, such as `10.0.2.0/24`. |
| NAT gateway | A VPC component in a public subnet. It lets resources in private subnets start connections out to the internet. |

---

### 1. One ENI for every task

Imagine you run two tasks on one container instance in the `ECSDemo` cluster. One is the public `WebServers` nginx task from [Lesson 11](11-launch-web-server-as-a-task.md). The other is an internal admin page. You want the web task open to the load balancer, and the admin task open only to your office. [Lesson 13](13-ecs-bridge-networks.md#limit-2-one-security-group-for-every-container-on-the-host) showed that `bridge` mode cannot do this. That goal needs three things:

- A separate ENI for each task.
- A separate IP address for each task.
- A separate security group on each card.

`awsvpc` mode gives you all three.

#### The host's own ENI

The primary ENI's job is to carry the host's own traffic. The EC2 instance got it at launch, in a private subnet such as `PrivateSubnet1` (`10.0.2.0/24`). The ECS agent uses it to talk to Amazon ECS, and Docker uses it to pull images on EC2 hosts.

#### Each task's ENI

A task ENI's job is to carry one task's traffic, and nothing else. When you start a task in `awsvpc` mode, ECS does three things:

1. ECS creates a new ENI in the subnet you chose. The ENI gets a free private IP address from that subnet, such as `10.0.2.51`.
2. ECS attaches the ENI to the host. The task shows the `PROVISIONING` status while this happens.
3. The ECS agent puts the task's containers behind that ENI. The containers now use `10.0.2.51` as their address.

When the task stops, ECS detaches and deletes the ENI, and the address goes back to the subnet.

Think of a shared office building. In `bridge` mode, every company uses the building's one front desk. In `awsvpc` mode, each company gets its own street door, its own address, and its own lock.

**Important:** ECS owns the task ENI. You cannot detach it or change it in the EC2 console. To remove it, stop the task.

![awsvpc mode on one EC2 instance in a private subnet 172.31.16.0/20: the host's ENI (green box) serves host processes, and two task ENIs (red box), 172.31.16.1 and 172.31.16.2, each lead straight to a container on port 80](../images/14-awsvpc-task-enis.png)

The green box is the host's primary ENI. The red box holds two task ENIs, one per container. Each container listens on port 80, and traffic reaches it through its own ENI with no bridge in between. The addresses in the picture are simplified: in a real subnet, the first four addresses are reserved, so the lowest usable one ends in `.4`.

#### A security group on each task

Because each task has its own ENI, you choose its security groups when you run the task. You can give each task up to 5 security groups.

| Task | Its ENI | Its security group allows |
|:---|:---|:---|
| `WebServers` | `10.0.2.51` | Port 80 from the load balancer's security group |
| Admin page | `10.0.2.52` | Port 80 from your office network only |

Both tasks can run on the same host, and neither rule affects the other.

#### Let's follow what happens

Your office computer opens the admin page at `10.0.2.52`, through your company's VPN into the VPC.

1. **Your computer** sends the request to `10.0.2.52`, port 80. The VPC's route table delivers it to `PrivateSubnet1`.
2. **The VPC** hands the request to the ENI that owns `10.0.2.52`. That is the admin task's ENI, attached to the host.
3. **The admin task's security group** checks the source. Your office network is allowed, so the request passes.
4. **The admin container** receives it on port 80 and answers. The reply leaves through the same ENI.

If the same computer tried `10.0.2.51`, the web task's security group would drop the request at step 3.

#### A task with several containers

A task can hold more than one container, but it still gets only one ENI. All its containers share that ENI, its IP address, and its security groups.

ECS puts every container in the task into one shared *network namespace*, which holds the task's ENI. The containers behave like two programs on one computer: they share one address, and each one owns its own port.

For example, a `WebShop` task runs two containers, with the task ENI `10.0.2.53`:

| Container | Listens on | Reached from outside at |
|:---|:---|:---|
| `nginx`, the front end | Port 80 | `10.0.2.53:80` |
| `MyWebApi`, a .NET API | Port 5000 | `10.0.2.53:5000` |

Let's follow a request to the API:

1. **A client** sends a request to `10.0.2.53`, port 5000. The VPC delivers it to the `WebShop` task's ENI.
2. **The task's security group** checks that port 5000 is allowed from that client.
3. **Linux inside the task** hands the request to the process that listens on port 5000. That is the `MyWebApi` container. A request for port 80 would go to `nginx` instead.
4. **`MyWebApi`** answers, and the reply leaves through the same ENI.

Three rules follow from this:

- **Each container needs its own port.** Two containers in one task cannot both listen on port 80. The second one fails to start its server, because the port is already taken.
- **Containers in one task talk over `localhost`.** For example, `nginx` sends requests to `http://localhost:5000` to reach the API. That traffic never leaves the task.
- **Security groups cover the whole task.** If one container needs different security group rules, put it in its own task.

**Important:** When an ECS service connects a task to a load balancer, you name the container and its port, such as `nginx` and `80`. ECS then registers `10.0.2.53:80` in the target group, so the load balancer reaches the right container.

---

### 2. Traffic goes straight to the task

In `awsvpc` mode, a load balancer sends each request directly to a task's own IP address. No host port sits in between.

#### No port mapping

In `bridge` mode, two copies of nginx clashed on host port 80. In `awsvpc` mode, each copy has its own IP address, so each can use port 80. You write only the container port.

```jsonc
"networkMode": "awsvpc",            // each task gets its own ENI
"portMappings": [
  {
    "containerPort": 80,            // nginx listens on 80 at the task's own IP address
    "protocol": "tcp"               // no hostPort: in awsvpc mode it must be left out or equal containerPort
  }
]
```

This is like running `docker run nginx` with no `-p` flag at all ([port mapping in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/03_DockerRun/02_PortMapping.md)). Each task is reachable on its own address instead.

#### The load balancer target type must be `ip`

A target group lists where an Application Load Balancer sends traffic. There are two target types, and they are easy to mix up.

| Target type | Each entry is | Works with |
|:---|:---|:---|
| `instance` | An EC2 instance ID plus a port | `bridge` mode |
| `ip` | An IP address plus a port | `awsvpc` mode, on EC2 and Fargate |

**Important:** For `awsvpc` tasks, create the target group with target type `ip`. An `awsvpc` task belongs to an ENI, not to an EC2 instance, so type `instance` cannot point at it.

#### Let's follow what happens

Two copies of `WebServers` run on one host. ECS gave them `10.0.2.51` and `10.0.2.52`. An ECS service registered both in the ALB's target group. Registration, health checks, and draining work as in [Lesson 13](13-ecs-bridge-networks.md#4-how-the-load-balancer-finds-each-container). The only difference is the target: the task's IP address and port 80, not an instance ID and a host port.

1. **A browser** sends a request to the Application Load Balancer in the public subnets.
2. **The ALB** looks at its target group. It holds two entries: `10.0.2.51:80` and `10.0.2.52:80`.
3. **The ALB** picks one, say `10.0.2.52:80`, and sends the request there.
4. **The VPC** delivers the request to the ENI that owns `10.0.2.52`.
5. **That task's security group** checks that port 80 is allowed from the ALB's security group.
6. **nginx** in the second container answers. The reply goes back to the ALB, and the ALB returns it to the browser.

```mermaid
flowchart LR
    B["Browser"] --> ALB["Application Load Balancer<br/>(ELB, public subnets)"]
    subgraph HOST["EC2 container instance, PrivateSubnet1"]
        H["Primary ENI 10.0.2.32<br/>ECS agent, Docker"]
        E1["Task ENI 10.0.2.51"] --> C1["Container 1<br/>port 80"]
        E2["Task ENI 10.0.2.52"] --> C2["Container 2<br/>port 80"]
    end
    ALB --> E1
    ALB --> E2
    style ALB fill:#1f4e79,color:#ffffff
    classDef box fill:#1f2937,stroke:#93c5fd,color:#f9fafb
    class B,H,E1,E2,C1,C2 box
```

#### Why latency is lower

In `bridge` mode, every request passed through the Docker bridge, which is software running on the host. The host's processor had to handle each packet on the way in and out. In `awsvpc` mode, traffic arrives at the task's ENI and goes straight to the container. With one less software step on the path, each request has slightly lower latency, and the host spends less effort on forwarding.

---

### 3. The two limits: ENIs and IP addresses

`awsvpc` mode costs two resources for every task: one ENI on the host, and one IP address in the subnet.

#### Limit 1: ENIs per instance type

Each EC2 instance type allows a fixed number of ENIs. The host's primary ENI counts as one of them. So the number of `awsvpc` tasks on a host is the ENI limit minus one.

| Instance type | ENIs allowed | `awsvpc` tasks per host, without trunking |
|:---|:---|:---|
| `t3.micro` | 2 | 1 |
| `t3.medium` | 3 | 2 |
| `m5.large` | 3 | 2 |
| `c5.2xlarge` | 4 | 3 |

Small instance types allow only 2 or 3 ENIs. The largest types allow dozens. To check any type, run:

```powershell
# Show how many ENIs an instance type allows
#   --instance-types : the types to look up
#   --query          : print only the type name and its ENI limit
aws ec2 describe-instance-types --region us-west-2 --instance-types t3.medium m5.large `
  --query "InstanceTypes[].[InstanceType,NetworkInfo.MaximumNetworkInterfaces]" --output table
```

**Important:** A host with no free ENI takes no new `awsvpc` tasks. This happens even when the host has plenty of free CPU and memory.

#### ENI trunking raises the limit

ENI trunking's job is to fit more task ENIs on one host. ECS attaches one special "trunk" ENI to the host, and task ENIs share it.

| Instance type | Tasks without trunking | Tasks with trunking |
|:---|:---|:---|
| `c5.large` | 2 | 10 |
| `m5.large` | 2 | 10 |

- You turn it on with the `awsvpcTrunking` ECS account setting, and only hosts launched afterwards get it.
- It works only on supported instance types. The `t3` family is not supported.
- It does not work on Windows hosts or in shared subnets.

```powershell
# Turn on ENI trunking for all IAM users and roles in this account and Region
#   --name  : the account setting to change
#   --value : enabled or disabled
aws ecs put-account-setting-default --region us-west-2 --name awsvpcTrunking --value enabled
```

#### Limit 2: IP addresses in the subnet

Every running `awsvpc` task takes one private IP address from its subnet's CIDR block. A busy cluster can run a subnet dry.

AWS reserves 5 addresses in every subnet. In `PrivateSubnet1` (`10.0.2.0/24`), those are `10.0.2.0` to `10.0.2.3`, and `10.0.2.255`. That leaves 251 addresses for hosts, task ENIs, and anything else in the subnet.

For example, two hosts and 300 tasks need 302 addresses. A `/24` subnet cannot hold them. Plan a bigger subnet, such as a `/20` with 4,091 usable addresses, before you grow.

---

### 4. How awsvpc tasks reach the internet

Tasks often need to reach the outside: Amazon ECR or Docker Hub for images, Amazon S3 for data, Amazon CloudWatch Logs for logs. How they get out differs between EC2 and Fargate.

#### EC2 versus Fargate

| Launch type | Can a task ENI have a public IP? | How the task reaches the internet | Use it when |
|:---|:---|:---|:---|
| ECS on EC2 | No, never | A private subnet whose route table points at a NAT gateway | You run your own hosts |
| ECS on Fargate | Yes, if it sits in a public subnet | A public IP, or a private subnet with a NAT gateway | You do not want to manage hosts |

**Important:** On EC2, the host pulls the container image through its own primary ENI. On Fargate there is no host you can see, so the task pulls the image through its own ENI. A Fargate task with no public IP and no NAT gateway fails to start, because it cannot pull its image.

#### Let's follow a Fargate task starting in a private subnet

1. **You** run a Fargate task in `PrivateSubnet1`, with public IP turned off.
2. **ECS** creates the task ENI, `10.0.2.60`, in that subnet.
3. **The task** asks Amazon ECR for its image. The request leaves through the task ENI.
4. **The private subnet's route table** sends the request to the NAT gateway in `PublicSubnet1`.
5. **The NAT gateway** forwards it to Amazon ECR through the internet gateway. The image comes back by the same path.
6. **The containers** start once the image has arrived.

[How traffic moves in a VPC](09a-vpc-traffic-flows.md#6-outbound-from-a-private-subnet-the-nat-gateway) follows the NAT gateway hops in detail. VPC endpoints are the private alternative, listed in [Lesson 9](09-configure-vpc-and-networking.md#three-ways-to-give-hosts-outbound-access).

---

### 5. Bridge mode versus awsvpc mode

Both modes run the same containers. They differ in what each task owns.

| | `bridge` mode | `awsvpc` mode |
|:---|:---|:---|
| What the task owns | A container address inside the host only | Its own ENI and VPC IP address |
| Security groups | The host's, shared with every container on the host | Its own |
| Tasks per host limited by | Free host ports and resources | Free ENIs and resources |
| Use it when | Many small, trusted tasks share a host and ENIs are scarce | Tasks need isolation, a load balancer by IP, or Fargate |

AWS recommends `awsvpc` mode for most new workloads. `bridge` mode still fits when you must pack many tasks onto small hosts.

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "In `awsvpc` mode I still need dynamic host ports for two copies on one host." | Each task has its own IP address, so both copies use port 80. No host port is involved. |
| "A host with free CPU and memory can always take another `awsvpc` task." | The host also needs a free ENI. A `t3.medium` runs at most 2 `awsvpc` tasks without trunking. |
| "Target type `instance` works for `awsvpc` tasks." | An `awsvpc` task belongs to an ENI, not an instance. The target group must use type `ip`. |
| "I can give an `awsvpc` task on EC2 a public IP." | Only Fargate tasks can have a public IP. On EC2, tasks reach the internet through a NAT gateway. |
| "The host's ENI counts only for the host, so all ENIs are free for tasks." | The primary ENI counts toward the limit. Tasks get the limit minus one. |
| "Each container in a task gets its own ENI and IP address." | One ENI serves the whole task. Its containers share the IP address and are told apart by port. |

---

### Test yourself

<details>
<summary>1. Two copies of nginx run on one host in <code>awsvpc</code> mode. Both listen on port 80. Why is there no clash?</summary>

Each task has its own ENI with its own IP address. Port 80 on `10.0.2.51` and port 80 on `10.0.2.52` are different places, so no host port is shared.
</details>

<details>
<summary>2. Your hosts are <code>m5.large</code>. How many <code>awsvpc</code> tasks fit on one host, with and without ENI trunking?</summary>

Without trunking, 2: the instance allows 3 ENIs, and the host's primary ENI uses one. With trunking turned on through `awsvpcTrunking`, 10.
</details>

<details>
<summary>3. A Fargate task in a private subnet with no NAT gateway and no VPC endpoints stays stuck and then stops. Why?</summary>

On Fargate, the task pulls its image through its own ENI. With no route out, it cannot reach Amazon ECR, so the image never arrives.
</details>

<details>
<summary>4. Why does <code>awsvpc</code> mode have lower latency than <code>bridge</code> mode?</summary>

In `bridge` mode, every packet passes through the Docker bridge, which is software on the host. In `awsvpc` mode, traffic goes straight to the task's ENI, so there is one less software step.
</details>

You should be able to explain these without looking:

1. What the host's primary ENI does, and what a task ENI does.
2. Why `awsvpc` mode allows a security group per task and `bridge` mode does not.
3. The two resources every `awsvpc` task uses up, and how to plan for each.

---

### Practical notes

#### Cost

- Task ENIs and their private IP addresses cost nothing extra.
- Hitting the ENI limit can force you onto bigger or more hosts. Compare that cost with turning on ENI trunking.
- A NAT gateway bills by the hour and per GB. On Fargate, a public IP in a public subnet avoids it for tests, but public IPv4 addresses also bill by the hour.

#### Limits

- Tasks per host equal the instance type's ENI limit minus one, unless trunking is on.
- Every task uses one subnet address, and 5 addresses per subnet are reserved.
- A task can have up to 5 security groups and up to 16 subnets in its network configuration.

#### Security

- Give each kind of task its own security group. Allow traffic in only from the sources it needs, such as the ALB's security group.
- Keep tasks in private subnets in production. Use public IPs only for short tests on Fargate.

#### Real-world pitfalls

- Starting an `awsvpc` task on EC2 takes a little longer, because ECS must create and attach the ENI first.
- Turning on `awsvpcTrunking` affects only hosts launched afterwards. Replace old hosts to get the benefit.
- AWS publishes an [Amazon ECS best practices guide](https://docs.aws.amazon.com/AmazonECS/latest/bestpracticesguide/intro.html) with more advice on networking, task sizing, and faster deployments.

---

## My notes / practice

These tasks need the `ECSDemo` cluster from [Lesson 10](10-create-an-ecs-cluster.md), in `us-west-2`, and the `TestEC2` test instance with its `TestServerSG` security group from [Lesson 11](11-launch-web-server-as-a-task.md). Replace every `sg-`, `subnet-`, and `vpc-` value with your own.

- [ ] **Check your hosts' ENI limit.** Run the `describe-instance-types` command from section 3 for your hosts' instance type. Work out how many `awsvpc` tasks fit on each host.
- [ ] **Create a security group for the task.** It allows port 80 only from `TestEC2`.

  ```powershell
  # Create WebTaskSG in the ECSDemo VPC
  #   --group-name  : the name you will see in the console
  #   --description : required free text
  #   --vpc-id      : the ECSDemo VPC
  aws ec2 create-security-group --region us-west-2 --group-name WebTaskSG `
    --description "awsvpc WebServers tasks" --vpc-id vpc-0123456789abcdef0

  # Allow port 80 into WebTaskSG, but only from TestServerSG
  #   --group-id     : WebTaskSG, from the previous command's output
  #   --source-group : TestServerSG, so only the test instance may connect
  aws ec2 authorize-security-group-ingress --region us-west-2 --group-id sg-0aaaaaaaaaaaaaaaa `
    --protocol tcp --port 80 --source-group sg-0fedcba9876543210
  ```
- [ ] **Register an awsvpc revision.** Save this as `C:\ecs-practice\webservers-awsvpc.json`, then register it.

  ```json
  {
    "family": "WebServers",
    "requiresCompatibilities": ["EC2"],
    "networkMode": "awsvpc",
    "cpu": "256",
    "memory": "256",
    "containerDefinitions": [
      {
        "name": "WebServerContainer",
        "image": "nginx:latest",
        "essential": true,
        "portMappings": [ { "containerPort": 80, "protocol": "tcp" } ]
      }
    ]
  }
  ```

  ```powershell
  # Save a new revision of WebServers that uses awsvpc mode
  aws ecs register-task-definition --region us-west-2 `
    --cli-input-json file://C:/ecs-practice/webservers-awsvpc.json
  ```
- [ ] **Run two copies.** In the console, the **Networking** section of **Run task** asks for the subnets and security group.

  **Warning:** If the cluster has zero hosts, this starts hosts that bill by the hour. Two `t3.medium` hosts cost about $2 per day together.

  ```powershell
  # Run two awsvpc copies of WebServers
  #   --network-configuration : the subnet for each task ENI, its security group,
  #                             and assignPublicIp=DISABLED (required on EC2)
  aws ecs run-task --region us-west-2 --cluster ECSDemo --task-definition WebServers --count 2 `
    --capacity-provider-strategy capacityProvider=Infra-ECS-Cluster-ECSDemo-a1b2c3d4-AsgCapacityProvider-EXAMPLE,weight=1 `
    --network-configuration "awsvpcConfiguration={subnets=[subnet-0123456789abcdef0],securityGroups=[sg-0aaaaaaaaaaaaaaaa],assignPublicIp=DISABLED}"
  ```
- [ ] **Find each task's IP address.** Open each task's **Networking** tab, or run:

  ```powershell
  # Print the private IP address of each task's ENI (use task IDs from list-tasks)
  aws ecs describe-tasks --region us-west-2 --cluster ECSDemo `
    --tasks 0a1b2c3d4e5f60789abcdef012345678 1b2c3d4e5f60789abcdef0123456789a `
    --query "tasks[].attachments[].details[?name=='privateIPv4Address'].value" --output text
  ```
- [ ] **Test each copy on port 80.** On `TestEC2`, run `curl http://10.0.2.51` and `curl http://10.0.2.52` with your tasks' addresses. Both answer on port 80.
- [ ] **See the ENIs.** In EC2, **Network interfaces**, find the two task ENIs. Their description starts with `arn:aws:ecs`, and their attachment cannot be changed.
- [ ] **Clean up:**
  1. In ECS, `ECSDemo`, **Tasks** tab, select both tasks and choose **Stop**. ECS deletes their ENIs.
  2. Delete `WebTaskSG` once its ENIs are gone.
  3. Terminate `TestEC2` and delete `TestServerSG`, as in [Lesson 11](11-launch-web-server-as-a-task.md#my-notes--practice).
  4. In EC2, **Auto Scaling groups**, set desired capacity to 0 so the hosts terminate.
  5. If you are not continuing today, delete the cluster and the network stack as in [Lesson 10](10-create-an-ecs-cluster.md#my-notes--practice).

  ```powershell
  # The same cleanup with the CLI
  aws ecs stop-task --region us-west-2 --cluster ECSDemo --task 0a1b2c3d4e5f60789abcdef012345678  # repeat for each task ID
  aws ec2 delete-security-group --region us-west-2 --group-id sg-0aaaaaaaaaaaaaaaa                 # WebTaskSG
  $asg = "Infra-ECS-Cluster-ECSDemo-a1b2c3d4-ECSAutoScalingGroup-EXAMPLE"                       # your group name
  aws autoscaling update-auto-scaling-group --region us-west-2 --auto-scaling-group-name $asg `
    --min-size 0 --desired-capacity 0                                                             # terminate all hosts
  ```

---

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 13: ECS Bridge Networks](13-ecs-bridge-networks.md) | [Course index](../README.md) | [Lesson 15: ECS Tasks and Services →](15-ecs-tasks-and-services.md) |
