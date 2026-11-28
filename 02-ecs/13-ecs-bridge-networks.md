# Lesson 13 — ECS Bridge Networks

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 2:** ECS &nbsp;·&nbsp; **Completed:** November 27, 2026

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 12: Modify an ECS Cluster](12-modify-an-ecs-cluster.md) | [Course index](../README.md) | [Lesson 14: ECS AWSVPC Networks →](14-ecs-awsvpc-networks.md) |

---

**On this page**

| Section | What it covers |
|:---|:---|
| [Revision summary](#revision-summary) | The whole lesson on one screen |
| [Words to know](#words-to-know) | Every term, in plain words |
| [1. How the bridge connects a host to its containers](#1-how-the-bridge-connects-a-host-to-its-containers) | The host's ENI, the bridge, and the container's private address |
| [2. Static port mapping and its two limits](#2-static-port-mapping-and-its-two-limits) | One copy per host port, and one security group for every container |
| [3. Dynamic port mapping](#3-dynamic-port-mapping) | Host port 0, the ephemeral range, and network bindings |
| [4. How the load balancer finds each container](#4-how-the-load-balancer-finds-each-container) | Target groups, how an ECS service registers and removes each task, health checks, draining |
| [5. The NAT gateway: how hosts reach AWS services](#5-the-nat-gateway-how-hosts-reach-aws-services) | What the ECS agent and the containers must reach, and how |
| [Common mix-ups](#common-mix-ups) | Wrong ideas beginners often have |
| [Test yourself](#test-yourself) | Four quiz questions |
| [Practical notes](#practical-notes) | Cost, security, and pitfalls |
| [My notes / practice](#my-notes--practice) | Hands-on tasks and cleanup |

---

### Revision summary

**Why it matters:** In `bridge` mode, every container on a host shares the host's one IP address. Port mapping decides which container gets which traffic, and the wrong choice stops you running more than one copy per host.

#### How bridge mode reaches a container

1. A request arrives at the host's elastic network interface (ENI), on a host port.
2. A port mapping rule on the host sends it across Docker's bridge network to the matching container.
3. The container receives it on its own container port, such as 80.

`bridge` mode works only for tasks on EC2 container instances. Fargate supports only `awsvpc` mode.

#### Static versus dynamic port mapping

| | Static port mapping | Dynamic port mapping |
|:---|:---|:---|
| Host port in the task definition | A fixed number, such as `80` | `0`, or left out |
| Copies of the task per host | One | Many, each on a different host port |
| How clients find a copy | Host IP address and the fixed port | A load balancer that ECS keeps up to date |
| Use it when | One copy per host is enough, or for a quick test | Many copies share a host behind a load balancer |

#### The two limits of bridge mode

| Limit | Fix |
|:---|:---|
| A fixed host port fits only one copy of a task on each host | Dynamic port mapping |
| Every container on a host shares the host's security group | `awsvpc` mode, which gives each task its own ENI and security group ([Lesson 14](14-ecs-awsvpc-networks.md)) |

#### Where dynamic host ports come from

- Docker picks a free port from the host's ephemeral port range. Linux lists it in `/proc/sys/net/ipv4/ip_local_port_range`, usually 32768 to 60999.
- If that setting is missing, the range is 49153 to 65535.
- Ports 22, 2375, 2376, and 51678 to 51680 are reserved on every host. A host can have at most 100 reserved ports.
- Never set a fixed host port inside the ephemeral range.
- ECS records each task's host port in its network bindings.

#### How the load balancer finds each container

ECS tracks the host ports. An ECS service tells the Application Load Balancer (ALB) about them. The ALB spreads the requests.

1. The ECS service starts a task. Docker picks a free host port, such as 32770.
2. The ECS agent reports that network binding to ECS.
3. The ECS service registers the target, the instance ID plus host port 32770, in the ALB's target group. The target group uses target type `instance`.
4. The ALB health-checks the target on port 32770. Once it is healthy, the ALB sends it requests.
5. When the task stops, the service deregisters the target. The ALB drains it for the deregistration delay, 300 seconds by default, before ECS stops the task.

- The service's `loadBalancers` setting names the target group, the container, and its container port.
- Only an ECS service registers tasks. Tasks started with **Run task** are never registered.
- The container instances' security group must allow the ephemeral range from the ALB's security group.

#### Why the hosts need the NAT gateway

| Who | Must reach | Why |
|:---|:---|:---|
| The ECS agent | Amazon ECS | Register the host, report tasks and resource use, receive start and stop orders |
| The ECS agent and Docker | Amazon ECR | Pull container images |
| Your app in a container | Amazon S3, Amazon DynamoDB | Read and write data |

Hosts in a private subnet reach these public AWS endpoints through a NAT gateway. VPC endpoints are the private alternative.

#### When to use each choice

| Choice | Use it when | Example |
|:---|:---|:---|
| Static port mapping | One copy per host, or a quick test | Testing nginx with `curl` on port 80 |
| Dynamic port mapping | Several copies per host behind an Application Load Balancer | A web API with six copies on two hosts |
| `awsvpc` mode instead of `bridge` | Tasks need their own security groups, or run on Fargate | A payments API that only the web tier may call |
| NAT gateway | Hosts in private subnets need many AWS services or the internet | Pulling images from Docker Hub |
| Gateway VPC endpoint | Containers move a lot of data to S3 or DynamoDB | A task that writes log files to S3 all day |

#### Key takeaways

- **A teammate's second copy of a task will not start on a busy host:** The task uses a static host port, and a host has only one of each port. Set the host port to 0 and put a load balancer in front.
- **A security reviewer wants different security group rules for two containers on one host:** `bridge` mode cannot do that, because both share the host's security group. Use `awsvpc` mode.
- **New hosts start but never join the cluster:** The ECS agent cannot reach Amazon ECS. Check the private subnet's route to the NAT gateway, or the VPC endpoints.

---

### Words to know

| Term | Plain meaning |
|:---|:---|
| Network mode | A task definition setting that says how its containers connect to the network: `bridge`, `awsvpc`, `host`, or `none`. |
| `bridge` mode | Docker gives each container a private address inside the host. Traffic reaches it through a port on the host. EC2 hosts only. |
| `awsvpc` mode | Each task gets its own ENI, with its own VPC IP address and security group. Required on Fargate. |
| Elastic network interface (ENI) | A VPC component that an EC2 instance uses to send and receive traffic. It holds the instance's private IP address, and security groups attach to it. |
| Docker bridge (`docker0`) | A software bridge (a Linux bridge) that Docker creates inside the host. Containers connect to it, and it links them to the host's ENI. |
| Port mapping | A rule that sends traffic from a host port to a container port. ECS writes it in the task definition as `hostPort` and `containerPort`. |
| Static port mapping | You choose the host port yourself, such as 80. |
| Dynamic port mapping | You set the host port to 0 or leave it out, and Docker picks a free one. |
| Ephemeral port range | A block of high port numbers that Linux hands out for short-term use. Dynamic host ports come from here. |
| Reserved ports | Host ports that ECS never gives to a task, because the host already uses them. |
| Network bindings | The part of a running task's details that shows which host port maps to which container port. |
| Application Load Balancer (ALB) | A load balancer from Elastic Load Balancing (ELB). It spreads web requests across many targets. |
| Listener | The part of an ALB that waits on a port, such as HTTP 80, and forwards requests to a target group. |
| Target group | The list of places an ALB sends traffic to. In `bridge` mode, each entry is an EC2 instance ID plus a port. |
| Health check | A test request the ALB sends to each target, such as `GET /`. Only healthy targets receive traffic. |
| Deregistration delay | How long the ALB lets a removed target finish its open requests before it is fully removed. The default is 300 seconds. |
| ECS service | An ECS resource that keeps a chosen number of tasks running. It also registers them with a load balancer. A later lesson covers services in full. |
| NAT gateway | A VPC component in a public subnet. It lets hosts in private subnets start connections out to the internet, but nothing can start a connection in. |
| VPC endpoint | A private link from your VPC to an AWS service, so traffic does not use the internet. |

---

### 1. How the bridge connects a host to its containers

Imagine you run the `WebServers` nginx task from [Lesson 11](11-launch-web-server-as-a-task.md) on a container instance. Each host runs one copy on port 80. Traffic grows, and you want three copies on each host, behind one load balancer. That goal needs four things:

- A path from the host's ENI into each container: the **bridge**.
- A different host port for each copy: **dynamic port mapping**.
- A load balancer that knows every copy's port: ECS keeps it up to date.
- A way out to AWS for the host: the **NAT gateway**.

This section covers the first one. [Lesson 11](11-launch-web-server-as-a-task.md#bridge-network-mode-and-static-port-mapping) introduced `bridge` mode and compared it with `awsvpc`. Here you see what happens inside the host.

#### The pieces inside one host

| Piece | Where it lives | Its job |
|:---|:---|:---|
| The host's ENI, `10.0.2.32` | Attached to the EC2 instance, in a private subnet | Receives all traffic for the host. The host's security group sits here. |
| The Docker bridge, `docker0` | Inside the host's Linux system | Connects the containers to the host, like a small switch. |
| Each container's address, such as `172.17.0.2` | On the bridge network, inside the host only | Gives each container its own private address and its own port 80. |
| The port mapping rule | Set by Docker on the host, from the task definition | Says "traffic for host port X goes to container address Y, port Z". |

Think of an office building with one street address. The reception desk (the ENI) takes every visitor. The internal phone list (the port mapping) says which room (container) each visitor goes to.

**Important:** A container's `172.17.x.x` address exists only inside its host. Other instances in the VPC cannot use it. They must use the host's IP address and the host port.

#### Let's follow what happens

A test instance in the same VPC runs `curl http://10.0.2.32:80`.

1. **The test instance** sends the request to `10.0.2.32`, port 80. The VPC routes it to the host's subnet.
2. **The host's security group**, on its ENI, checks that port 80 is allowed.
3. **The host's Linux system** reads the port mapping rule: host port 80 goes to `172.17.0.2`, port 80.
4. **The Docker bridge** passes the request to the container at `172.17.0.2`.
5. **nginx** in the container answers. The reply goes back across the bridge and out of the same ENI.

#### EC2 versus Fargate

| Launch type | `bridge` mode | Use it when |
|:---|:---|:---|
| ECS on EC2 | Supported, and the default on Linux | You run your own hosts and want many small tasks to share one IP address |
| ECS on Fargate | Not supported; every task uses `awsvpc` | You do not want to manage hosts |

---

### 2. Static port mapping and its two limits

Static port mapping means you write a fixed host port in the task definition, such as `"hostPort": 80`. [Lesson 11](11-launch-web-server-as-a-task.md#bridge-network-mode-and-static-port-mapping) used it. It works well for one copy per host, but it has two limits.

#### Limit 1: one copy per host port

A host has only one port 80. The first copy of `WebServers` takes it. A second copy on the same host would need port 80 too.

![Static port mapping: traffic arrives at the ENI 10.0.2.32 of one EC2 instance in a private subnet, and a network bridge would have to send it to two containers that both listen on port 80](../images/13-static-port-mapping.png)

The picture shows the problem. Traffic for port 80 can go to only one container. The second container would never receive any.

In practice, ECS does not even start the second copy there. The ECS scheduler sees that host port 80 is taken, so it places the task on another host. If no host has port 80 free, the task cannot be placed. The same clash happens with plain Docker, where a second `docker run -p 80:80` fails because the port is already in use.

You could give each copy its own fixed host port, such as 8080 and 8081. That needs a separate task definition for each copy, and you must track every number by hand. It does not scale.

#### Limit 2: one security group for every container on the host

A security group is a set of traffic rules attached to an ENI. In `bridge` mode, the only ENI is the host's. So every container on the host shares the same rules.

For example, one host runs a public web container and an internal admin container. You want the web container open to everyone and the admin container open only to your office. In `bridge` mode you cannot: a rule that opens one opens both.

**Important:** Dynamic port mapping fixes Limit 1 only. Limit 2 needs `awsvpc` mode, where each task gets its own ENI and security group. A later lesson covers `awsvpc` mode.

---

### 3. Dynamic port mapping

Dynamic port mapping lets Docker choose a free host port for each copy of a task. Every copy keeps port 80 inside its container, but each one gets a different port on the host.

#### What you change in the task definition

You set the host port to `0`, or leave it out. Only the container port stays.

```jsonc
"portMappings": [
  {
    "containerPort": 80,   // nginx still listens on port 80 inside the container
    "hostPort": 0,         // 0 (or no hostPort at all) means: pick a free host port for each copy
    "protocol": "tcp"
  }
]
```

This is like `docker run -p 80 nginx` on your own computer, where Docker picks the host port ([port mapping in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/03_DockerRun/02_PortMapping.md)).

In the console, you open the task definition, choose **Create new revision**, and clear the **Host port** box.

#### Where the host port comes from

Docker picks an unused port from the host's *ephemeral port range*. This is a block of high port numbers that Linux keeps for short-term use.

| Setting | Value |
|:---|:---|
| Where Linux lists the range | `/proc/sys/net/ipv4/ip_local_port_range` on the host |
| Usual range on Amazon Linux | 32768 to 60999 |
| Range used if that setting is missing | 49153 to 65535 |
| Ports ECS never hands out | 22 (SSH), 2375 and 2376 (Docker), 51678 to 51680 (ECS agent) |
| Most reserved ports on one host | 100, including the defaults above |

**Warning:** Do not set a fixed host port inside the ephemeral range. A dynamic copy may already hold that port, and your task then fails to start.

![Dynamic port mapping: two requests arrive at the same ENI 10.0.2.32, one on port 47760 and one on port 47932, and the network bridge sends each to a different container on port 80](../images/13-dynamic-port-mapping.png)

The picture shows two copies on one host. Port 47760 on the host leads to the first container's port 80. Port 47932 leads to the second container's port 80.

#### The same with the AWS CLI

You write `webservers-dynamic.json` in your practice folder. The AWS CLI reads it and sends it to ECS.

```text
C:\ecs-practice\
├── webservers-taskdef.json    <- Lesson 11: static host port 80
└── webservers-dynamic.json    <- this lesson: host port 0
```

```json
{
  "family": "WebServers",
  "requiresCompatibilities": ["EC2"],
  "networkMode": "bridge",
  "cpu": "256",
  "memory": "256",
  "containerDefinitions": [
    {
      "name": "WebServerContainer",
      "image": "nginx:latest",
      "essential": true,
      "portMappings": [ { "containerPort": 80, "hostPort": 0, "protocol": "tcp" } ]
    }
  ]
}
```

```powershell
# Save a new revision of WebServers with a dynamic host port
aws ecs register-task-definition --region us-west-2 `
  --cli-input-json file://webservers-dynamic.json

# Run three copies through the capacity provider, packed onto as few hosts as possible
#   --placement-strategy type=binpack,field=memory : fill one host before using the next
aws ecs run-task --region us-west-2 --cluster ECSDemo `
  --task-definition WebServers --count 3 `
  --capacity-provider-strategy capacityProvider=Infra-ECS-Cluster-ECSDemo-a1b2c3d4-AsgCapacityProvider-EXAMPLE,weight=1 `
  --placement-strategy type=binpack,field=memory

# Show the host port Docker picked for each task (use task IDs from list-tasks)
aws ecs describe-tasks --region us-west-2 --cluster ECSDemo `
  --tasks 0a1b2c3d4e5f60789abcdef012345678 1b2c3d4e5f60789abcdef0123456789a `
  --query "tasks[].containers[].networkBindings[].[containerPort,hostPort]" --output table
```

---

### 4. How the load balancer finds each container

Dynamic port mapping solves one problem and creates another. Three copies of `WebServers` now run on one container instance, but on random host ports such as 32768, 32769, and 32770. A browser cannot guess those numbers, and they change every time a task restarts.

An Application Load Balancer (ALB) solves the second problem. Clients call one fixed address, the ALB's, on port 80. The ALB forwards each request to one of the containers, on whatever host port that container has right now.

**Important:** Two jobs are easy to mix up here. ECS *tracks* the host ports and tells the ALB about them. The ALB *uses* that list to spread requests. The ALB never discovers ports by itself, and the container instance never spreads traffic.

#### The pieces

| Piece | Service | Its job |
|:---|:---|:---|
| Application Load Balancer | ELB, in the public subnets | Receives every client request on one fixed address |
| Listener | ELB, part of the ALB | Waits on a port, such as HTTP 80, and forwards requests to a target group |
| Target group | ELB | Holds the current list of targets, and checks each one's health |
| ECS service | ECS | Keeps the chosen number of tasks running, and adds or removes each task in the target group |

#### The target group: one container instance, many targets

In `bridge` mode, the target group uses the target type `instance`. Each target is an EC2 instance ID plus a port. The same instance can appear many times, once for each host port.

| Target (instance ID) | Port | Which container it reaches |
|:---|:---|:---|
| `i-0abc123def4567890` | 32768 | Copy 1 of `WebServers` |
| `i-0abc123def4567890` | 32769 | Copy 2 of `WebServers` |
| `i-0abc123def4567890` | 32770 | Copy 3 of `WebServers` |

The port you give the target group when you create it is only a default. ECS overrides it with each task's real host port when it registers the task.

#### How the ECS service is connected to the target group

You link them once, when you create the ECS service. The service definition names the target group and the container that should receive the traffic.

```jsonc
"loadBalancers": [
  {
    "targetGroupArn": "arn:aws:elasticloadbalancing:us-west-2:123456789012:targetgroup/WebServersTG/0123456789abcdef", // which target group to keep up to date
    "containerName": "WebServerContainer",  // which container in the task receives traffic
    "containerPort": 80                     // its port inside the container; ECS looks up the matching host port
  }
]
```

**Important:** Only an ECS service registers tasks with a load balancer. Tasks you start with **Run task** never appear in a target group, even if they use dynamic ports.

#### Let's follow a new task joining the load balancer

The `WebServers` service wants three tasks, and two are running. The service starts the third.

1. **The ECS service** asks ECS to start one more `WebServers` task.
2. **ECS** picks the container instance `i-0abc123def4567890` (`10.0.2.32`), which has enough free CPU and memory.
3. **The ECS agent** on that instance tells Docker to start the container with host port 0.
4. **Docker** picks a free port from the ephemeral range, say 32770, and maps it to container port 80.
5. **The ECS agent** reports the network binding, host port 32770 to container port 80, back to ECS.
6. **The ECS service** registers the target `i-0abc123def4567890` port 32770 in the target group. It uses the container name and port from `loadBalancers` to pick the right binding.
7. **The ALB** starts health checks on that target. By default, it sends `GET /` to the same port that receives traffic, 32770.
8. **The ALB** marks the target healthy after enough checks pass in a row. Only then does it send real requests to it.

```mermaid
sequenceDiagram
    participant S as ECS service
    participant A as ECS agent on the container instance
    participant D as Docker
    participant T as Target group (ELB)
    participant L as ALB
    S->>A: Start a WebServers task
    A->>D: Run the container with host port 0
    D-->>A: Host port 32770 maps to container port 80
    A-->>S: Network binding 32770 to 80
    S->>T: Register i-0abc...:32770
    L->>D: Health check GET / on port 32770
    D-->>L: 200 OK
    Note over T,L: Target is healthy, so it now receives requests
```

#### Let's follow a request to one of the copies

Three copies of `WebServers` run on `10.0.2.32`, on host ports 32768, 32769, and 32770.

1. **A browser** sends a request to the ALB's DNS name on port 80.
2. **The ALB's listener** on port 80 forwards it to the target group.
3. **The ALB** picks one healthy target, say port 32769, and sends the request to `10.0.2.32:32769`.
4. **The container instance's security group** checks that the ephemeral range is allowed from the ALB's security group.
5. **The port mapping rule** on the container instance sends port 32769 across the Docker bridge to the second container's port 80.
6. **nginx** in the second container answers. The reply returns to the ALB, and the ALB returns it to the browser.

```mermaid
flowchart LR
    B["Browser"] --> ALB["Application Load Balancer<br/>(ELB, public subnets)<br/>listener on port 80"]
    subgraph HOST["EC2 container instance 10.0.2.32, private subnet"]
        P1["Host port 32768"] --> C1["Container 1<br/>port 80"]
        P2["Host port 32769"] --> C2["Container 2<br/>port 80"]
        P3["Host port 32770"] --> C3["Container 3<br/>port 80"]
    end
    ALB --> P1
    ALB --> P2
    ALB --> P3
    style ALB fill:#1f4e79,color:#ffffff
    classDef box fill:#1f2937,stroke:#93c5fd,color:#f9fafb
    class B,P1,P2,P3,C1,C2,C3 box
```

#### Let's follow a task leaving the load balancer

The service scales in from three tasks to two, or a deployment replaces a task.

1. **The ECS service** deregisters the target, for example port 32769, from the target group.
2. **The ALB** marks that target *draining*. It sends no new requests to it, but lets requests already in progress finish.
3. **The ALB** waits for the *deregistration delay*, 300 seconds by default, or until those requests end.
4. **ECS** stops the task. Docker sends `SIGTERM` to the container, then `SIGKILL` if it has not exited after the stop timeout, 30 seconds by default.
5. **Docker** frees host port 32769. A later task may get the same number.

**Important:** A target that fails its health checks is also taken out of rotation. The ECS service then stops that task and starts a new one. Set the service's *health check grace period* so a slow-starting app is not killed before it is ready.

#### The security group rule dynamic ports need

The container instances' security group must let the ALB reach every possible host port. A rule for port 80 alone is no longer enough, because health checks and requests both arrive on the high ports.

| Rule on the container instances' security group | Why |
|:---|:---|
| TCP 32768 to 65535, source: the ALB's security group | Covers every ephemeral port a copy might get, and only the ALB may use them |

**Warning:** Do not open this range to `0.0.0.0/0`. Anyone who can reach the container instance could then call any container directly and skip the load balancer.

#### The same with the AWS CLI

These commands build the load balancer pieces and a service that keeps the target group up to date. Replace every `subnet-`, `sg-`, `vpc-`, and ARN value with your own.

**Warning:** An Application Load Balancer bills for every hour it exists, about $0.55 per day plus traffic. Delete it when you finish.

```powershell
# 1. A target group of type instance (bridge mode)
#   --port 80             : only a default; ECS overrides it with each task's host port
#   --health-check-path / : the page the ALB requests to test each target
aws elbv2 create-target-group --region us-west-2 --name WebServersTG --target-type instance `
  --protocol HTTP --port 80 --vpc-id vpc-0123456789abcdef0 --health-check-path /

# 2. The ALB in the two public subnets, with its own security group
aws elbv2 create-load-balancer --region us-west-2 --name WebServersALB --type application `
  --subnets subnet-0aaaaaaaaaaaaaaa1 subnet-0aaaaaaaaaaaaaaa2 --security-groups sg-0bbbbbbbbbbbbbbbb

# 3. A listener on port 80 that forwards every request to the target group
aws elbv2 create-listener --region us-west-2 --load-balancer-arn <ALB ARN from step 2> `
  --protocol HTTP --port 80 --default-actions Type=forward,TargetGroupArn=<target group ARN from step 1>

# 4. An ECS service that runs three tasks and registers each one in the target group
#   --load-balancers : the target group, the container, and its container port
#   --health-check-grace-period-seconds : ignore failed health checks for the first 60 seconds
aws ecs create-service --region us-west-2 --cluster ECSDemo --service-name WebServersService `
  --task-definition WebServers --desired-count 3 `
  --capacity-provider-strategy capacityProvider=Infra-ECS-Cluster-ECSDemo-a1b2c3d4-AsgCapacityProvider-EXAMPLE,weight=1 `
  --load-balancers targetGroupArn=<target group ARN from step 1>,containerName=WebServerContainer,containerPort=80 `
  --health-check-grace-period-seconds 60

# 5. See the targets ECS registered, each with its own port and health
aws elbv2 describe-target-health --region us-west-2 --target-group-arn <target group ARN from step 1> `
  --query "TargetHealthDescriptions[].[Target.Id,Target.Port,TargetHealth.State]" --output table
```

AWS Cloud Map, a service discovery service, can also be kept up to date with each task's host port. A later lesson covers it.

---

### 5. The NAT gateway: how hosts reach AWS services

The NAT gateway's job is to let hosts in private subnets start connections out to the internet. [Lesson 9](09-configure-vpc-and-networking.md#2-why-the-container-instances-need-a-way-out) built it, and [How traffic moves in a VPC](09a-vpc-traffic-flows.md#6-outbound-from-a-private-subnet-the-nat-gateway) follows every hop. This section lists what actually uses it.

![NAT gateway: Amazon ECR, Amazon ECS, and DynamoDB sit outside the VPC; inside the VPC, a NAT gateway sits in a public subnet and an EC2 instance with a container sits in a private subnet](../images/13-nat-gateway.png)

Amazon ECR, Amazon ECS, and Amazon DynamoDB sit outside your VPC, on public AWS addresses. The host in the private subnet reaches them through the NAT gateway in the public subnet.

#### What the ECS agent sends and receives

The ECS agent is the software on each host that talks to Amazon ECS ([Lesson 8](08-ec2-container-hosts.md#4-the-ecs-agent)). It must reach ECS all the time, for three jobs:

1. It reports which tasks run on the host and their status.
2. It reports the host's resources, such as free CPU and memory, so ECS can place tasks.
3. It receives orders from ECS to start and stop tasks.

If the agent loses its path out, the host shows as disconnected in the cluster, and ECS stops placing tasks on it.

#### Other traffic that uses the same path

| Who on the host | Reaches | Why |
|:---|:---|:---|
| The ECS agent and Docker | Amazon ECR, or Docker Hub | Pull container images |
| Your app in a container | Amazon S3 or Amazon DynamoDB | Read and write data |
| The `awslogs` log driver | Amazon CloudWatch Logs | Send container output |

**Important:** In `bridge` mode, a container's outbound traffic leaves through the host's ENI. So it follows the host's route table, through the same NAT gateway.

#### The alternative: VPC endpoints

A VPC endpoint is a private link to one AWS service. [Lesson 9](09-configure-vpc-and-networking.md#three-ways-to-give-hosts-outbound-access) lists the endpoints ECS on EC2 needs. Two kinds matter here.

| Kind | Services | Cost | Use it when |
|:---|:---|:---|:---|
| Gateway endpoint | Amazon S3 and Amazon DynamoDB only | Free | Containers move a lot of data to S3 or DynamoDB |
| Interface endpoint | ECS, ECR, CloudWatch Logs, and most others | Hourly charge plus data | Hosts must have no internet path at all |

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "With static mapping, the second copy on a host shares port 80 with the first." | The second copy cannot get port 80. ECS places it on another host, or cannot place it at all. |
| "The ALB finds the containers' ports by itself." | ECS tracks the ports, and the ECS service registers each one in the target group. The ALB only uses that list. |
| "Dynamic port mapping lets each container have its own security group." | All containers still share the host's security group. Only `awsvpc` mode gives each task its own. |
| "A security group rule for port 80 is enough for dynamic ports." | The host ports are high, random numbers. Allow the ephemeral range from the load balancer's security group. |
| "Other instances can call a container on its `172.17.x.x` address." | That address exists only inside the host. Use the host's IP address and host port. |
| "`bridge` mode works on Fargate if I ask for it." | Fargate supports only `awsvpc` mode. |

---

### Test yourself

<details>
<summary>1. You want four copies of a web task on one host, all listening on port 80 inside the container. What do you set in the task definition?</summary>

Keep `containerPort` at 80 and set `hostPort` to 0, or leave it out. Docker then gives each copy its own free host port from the ephemeral range.
</details>

<details>
<summary>2. With dynamic ports, how does a load balancer know which host port each copy uses?</summary>

The ECS agent reports each task's host port to ECS. The ECS service then registers the instance ID plus that host port in the target group, and the ALB health-checks it before sending traffic. When a task stops, the service deregisters it.
</details>

<details>
<summary>3. A host runs a public web container and a private admin container in <code>bridge</code> mode. Can you give them different security group rules?</summary>

No. Both containers sit behind the host's one ENI and share its security group. Use `awsvpc` mode to give each task its own ENI and security group.
</details>

<details>
<summary>4. New hosts in a private subnet start but never appear in the cluster. What is a likely cause?</summary>

The ECS agent cannot reach Amazon ECS. The private subnet may be missing its route to the NAT gateway, or the VPC endpoints are not set up.
</details>

You should be able to explain these without looking:

1. Every hop of a request from the host's ENI, across the Docker bridge, to a container.
2. Why static mapping allows one copy per host, and how dynamic mapping fixes it.
3. Which limit of `bridge` mode dynamic mapping does not fix.

---

### Practical notes

#### Cost

- An Application Load Balancer bills for every hour it exists, plus a charge for the traffic it handles. Delete it when you finish practising.
- The NAT gateway bills by the hour and per GB of data. Image pulls and S3 traffic all count.
- Gateway endpoints for S3 and DynamoDB are free, and they take that traffic off the NAT gateway.

#### Security

- Open the ephemeral range on the hosts only to the load balancer's security group.
- In `bridge` mode, a weak container can reach every port that its neighbours on the host can. Keep untrusted workloads on separate hosts, or use `awsvpc` mode.

#### Real-world pitfalls

- Load balancer health checks go to each copy's own host port. The ALB follows the registered port automatically, so do not fix the health check port to 80.
- A host can hold at most 100 reserved ports. Dynamically assigned ports do not count towards that limit.
- Many tasks with dynamic ports use many host ports. A host's ephemeral range is shared with the host's own outbound connections, so very busy hosts can run short.

---

## My notes / practice

These tasks need the `ECSDemo` cluster from [Lesson 10](10-create-an-ecs-cluster.md), in `us-west-2`. They also need the `WebServers` task definition and the `TestEC2` test instance from [Lesson 11](11-launch-web-server-as-a-task.md).

- [ ] **Look inside a host.** Connect to a container instance with Session Manager or SSH from `TestEC2`. Run `cat /proc/sys/net/ipv4/ip_local_port_range` and note the range.
- [ ] **Create the dynamic revision.** Register `webservers-dynamic.json` as in section 3. In **Task definitions**, compare the port mappings of the old and new revisions.
- [ ] **Run three copies** with the `run-task` command from section 3.

  **Warning:** If the cluster has zero hosts, this starts two `t3.medium` hosts, about $2 per day together.
- [ ] **Find the host ports.** Open each task's **Networking** tab, or run the `describe-tasks` command. Check that each copy has a different host port and the same container port, 80.
- [ ] **Reach one copy directly.** Allow the ephemeral range from `TestServerSG` on `ECSDemoSG`, then `curl` a host on one of the ports.

  ```powershell
  # Let TestEC2 reach the dynamic ports on the container instances
  #   --group-id     : ECSDemoSG, the hosts' security group
  #   --port         : the whole ephemeral range
  #   --source-group : TestServerSG, so only the test instance may connect
  aws ec2 authorize-security-group-ingress --region us-west-2 --group-id sg-0123456789abcdef0 `
    --protocol tcp --port 32768-65535 --source-group sg-0fedcba9876543210
  ```

  ```bash
  curl http://10.0.2.32:32768    # on TestEC2: use a host IP and a host port from the network bindings
  ```
- [ ] **Put a load balancer in front.** Allow the ephemeral range on `ECSDemoSG` from the ALB's security group. Then run steps 1 to 5 of the CLI block in section 4. Open the ALB's DNS name in a browser, and run step 5 to see three targets on the same instance with different ports.

  **Warning:** The ALB bills by the hour, and the service keeps three tasks running until you delete it.
- [ ] **Clean up:**
  1. If you made the service, set its desired tasks to 0 and delete `WebServersService`. Then delete the ALB `WebServersALB` and the target group `WebServersTG` in EC2, **Load balancers** and **Target groups**.
  2. In ECS, `ECSDemo`, **Tasks** tab, select all tasks and choose **Stop**, then **Stop all**.
  3. Remove the ephemeral range rules from `ECSDemoSG`.
  4. Terminate `TestEC2` and delete `TestServerSG`, as in [Lesson 11](11-launch-web-server-as-a-task.md#my-notes--practice).
  5. In EC2, **Auto Scaling groups**, set desired capacity to 0 so the hosts terminate.
  6. If you are not continuing today, delete the cluster and the network stack as in [Lesson 10](10-create-an-ecs-cluster.md#my-notes--practice).

  ```powershell
  # The same cleanup with the CLI
  aws ecs delete-service --region us-west-2 --cluster ECSDemo --service WebServersService --force  # --force: delete without scaling to 0 first
  aws elbv2 delete-load-balancer --region us-west-2 --load-balancer-arn <ALB ARN>                   # also removes its listener
  aws elbv2 delete-target-group --region us-west-2 --target-group-arn <target group ARN>
  aws ecs stop-task --region us-west-2 --cluster ECSDemo --task 0a1b2c3d4e5f60789abcdef012345678  # repeat for each task ID
  aws ec2 revoke-security-group-ingress --region us-west-2 --group-id sg-0123456789abcdef0 `
    --protocol tcp --port 32768-65535 --source-group sg-0fedcba9876543210                         # remove the range rule
  $asg = "Infra-ECS-Cluster-ECSDemo-a1b2c3d4-ECSAutoScalingGroup-EXAMPLE"                       # your group name
  aws autoscaling update-auto-scaling-group --region us-west-2 --auto-scaling-group-name $asg `
    --min-size 0 --desired-capacity 0                                                             # terminate all hosts
  ```

---

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 12: Modify an ECS Cluster](12-modify-an-ecs-cluster.md) | [Course index](../README.md) | [Lesson 14: ECS AWSVPC Networks →](14-ecs-awsvpc-networks.md) |
