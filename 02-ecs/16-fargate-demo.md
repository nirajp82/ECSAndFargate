# Lesson 16 — Demo: Fargate

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 2:** ECS &nbsp;·&nbsp; **Completed:** November 28, 2026

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 15: ECS Tasks and Services](15-ecs-tasks-and-services.md) | [Course index](../README.md) | Lesson 17 (notes not written yet) |

---

**On this page**

| Section | What it covers |
|:---|:---|
| [Revision summary](#revision-summary) | The whole lesson on one screen |
| [Words to know](#words-to-know) | Every term, in plain words |
| [1. The goal and the pieces](#1-the-goal-and-the-pieces) | What you build, and where each piece lives |
| [2. Create the Application Load Balancer](#2-create-the-application-load-balancer) | The ALB, its security group, and the temporary listener |
| [3. Create the Fargate cluster](#3-create-the-fargate-cluster) | What the Fargate option sets up, and what it skips |
| [4. Register the task definition](#4-register-the-task-definition) | Task size, roles, the essential container, and port 80 |
| [5. Create the service](#5-create-the-service) | Launch type, desired count, networking, load balancing, auto scaling |
| [6. Test through the load balancer](#6-test-through-the-load-balancer) | Following one browser request to a task |
| [7. Look at the task ENIs](#7-look-at-the-task-enis) | Finding each task's ENI, subnet, and IP addresses |
| [8. Desired state and what happens when things fail](#8-desired-state-and-what-happens-when-things-fail) | Reconciling, a failed task, a failed EC2 container instance, and how Auto Scaling replaces it |
| [9. How Fargate changes the capacity model](#9-how-fargate-changes-the-capacity-model) | A pool of instances versus compute for each task |
| [10. Clean up](#10-clean-up) | What to delete, in which order, and why |
| [Common mix-ups](#common-mix-ups) | Wrong ideas beginners often have |
| [Test yourself](#test-yourself) | Four quiz questions |
| [Practical notes](#practical-notes) | Cost, security, and pitfalls |
| [My notes / practice](#my-notes--practice) | Hands-on tasks and cleanup |

---

### Revision summary

**Why it matters:** Fargate runs containers without any EC2 instances to create, patch, or scale. An Application Load Balancer gives the containers one public address.

#### What you build

| Piece | Service, and where it lives | Its job |
|:---|:---|:---|
| `ECSDemo` Application Load Balancer | ELB, in the two public subnets | Receives browser requests on port 80 |
| `DemoFG` target group, type `ip` | ELB | Lists the four tasks' private IP addresses |
| `ECSDemoFargate` cluster | ECS, in the region | Groups the tasks; Fargate supplies the compute |
| `FargateWeb` task definition | ECS | nginx, 0.5 vCPU and 1 GB, container port 80 |
| `FargateWebservers` service | ECS | Keeps four tasks running and registers them in `DemoFG` |
| Task ENIs | VPC, in the two private subnets | Give each task its own private IP address and security group |

#### The steps

1. Create the ALB in two public subnets, with a security group that allows HTTP 80. The console needs a listener, so add a temporary one, then delete it and its target group.
2. Create the cluster with **AWS Fargate (serverless)**. No Auto Scaling group and no EC2 instances are made.
3. Register the task definition for Fargate: 0.5 vCPU, 1 GB, one essential nginx container on port 80. No task role is needed.
4. Create the service: launch type Fargate, four tasks, and the two private subnets. Use the existing ALB with a new port 80 listener, a new target group, and a 30-second health check grace period.
5. Open the ALB's DNS name in a browser. The nginx welcome page appears.
6. In EC2, **Network interfaces**, the four ENIs whose description starts with `arn:aws:ecs` belong to the four tasks.

#### How the ALB spreads requests

- The ECS service registers each task's IP address and port in the target group, and removes stopped tasks.
- The ALB sends each request to one healthy target. By default it takes them in turn (round robin), across both Availability Zones.
- A target that fails its health checks gets no new requests until it passes again.

#### Desired state and failures

The service's desired count (4) is the *desired state*. The service scheduler compares it with the running count again and again, and starts or stops tasks to close any gap.

| What fails | Who fixes it | What happens |
|:---|:---|:---|
| A task (its essential container stops) | The ECS service | It starts a new task, and registers the new IP address in the target group |
| An EC2 container instance | The ECS service, and the Auto Scaling group | The service starts the lost tasks on other instances with room. The group replaces the instance. |
| Fargate's own compute | AWS, then the ECS service | The task stops, and the service starts a new one. You never see or replace a host. |

The Auto Scaling group restores container instances on its own. It health-checks each EC2 instance, terminates a failed one, and launches a replacement to get back to its desired capacity. The new instance's ECS agent joins the cluster.

#### Fargate versus EC2: the capacity model

| | ECS on EC2 | ECS on Fargate |
|:---|:---|:---|
| Where capacity comes from | A pool of EC2 instances you size in advance | AWS supplies exactly each task's CPU and memory when it starts |
| How tasks fit | ECS packs tasks onto instances with room | Each task runs alone in its own isolated compute |
| Scaling layers | Two: tasks, and the instances under them | One: tasks only |
| Cluster setup | Auto Scaling group, launch template, EC2 instances | Nothing beyond the cluster |
| Ports | You choose static or dynamic host ports | Only the container port; each task has its own IP |
| You pay for | The EC2 instances, full or empty | Each task's CPU and memory, per second |
| Use it when | You want to manage and pack your own instances | You want AWS to run the compute for you |

#### Clean up in this order

1. Delete the service. ECS stops its four tasks and removes their ENIs.
2. Deregister the task definition revision, then delete it.
3. Delete the port 80 listener, then the `DemoFG` target group.
4. Delete the ALB and the cluster when you no longer need them. The ALB bills every hour it exists.

#### When to use each choice

| Choice | Use it when | Example |
|:---|:---|:---|
| Private subnets for tasks | The app is reached only through a load balancer | A public website behind an ALB |
| Public IP turned off | Tasks sit in private subnets with a NAT gateway | The four nginx tasks here |
| Launch type `FARGATE` | Every task of the service must run on regular Fargate | A simple web service |
| Capacity provider strategy | You want to mix Fargate and Fargate Spot | Two tasks on Fargate, the rest on Spot |
| Health check grace period | The app needs time to start before health checks count | 30 seconds for nginx, more for a slow API |

#### Key takeaways

- **A teammate asks how many EC2 instances the Fargate cluster needs:** None. Fargate supplies the compute for each task, and you pay only for each task's CPU and memory.
- **The ALB shows all targets unhealthy:** Check that the tasks' security group allows TCP 80 from the ALB's security group. Then check that the target group's type is `ip`.
- **A manager asks why the tasks have public IP addresses in private subnets:** The public IP setting was left on. Nobody can reach them from the internet, but each address costs money, so turn it off.

---

### Words to know

| Term | Plain meaning |
|:---|:---|
| Fargate | An AWS compute engine that runs each ECS task without EC2 instances you can see or manage ([Lesson 7](07-intro-to-fargate.md)). |
| Capacity provider | A source of compute for a cluster, such as `FARGATE`, `FARGATE_SPOT`, or an Auto Scaling group. |
| Launch type | A simple setting that says where a service's tasks run: `FARGATE` or `EC2`. |
| Task definition | The recipe for a task: image, CPU, memory, ports, roles ([Lesson 11](11-launch-web-server-as-a-task.md)). |
| Essential container | A container the task cannot live without. If it stops, ECS stops the whole task. |
| Service | An ECS feature that keeps a set number of tasks running and replaces failed ones ([Lesson 15](15-ecs-tasks-and-services.md#4-a-task-versus-a-service)). |
| Desired count | How many tasks a service keeps running. |
| Desired state | The goal you set, such as "four tasks running". ECS keeps working until the real state matches it. |
| Service scheduler | The part of ECS that runs services. It starts and stops tasks to match the desired count. |
| Round robin | Taking turns: request 1 goes to the first target, request 2 to the next, and so on. |
| Auto Scaling group | An Amazon EC2 Auto Scaling feature that keeps a set number of EC2 instances running and replaces failed ones. |
| Container instance | An EC2 instance that runs the ECS agent and is registered to a cluster ([Lesson 8](08-ec2-container-hosts.md)). |
| Application Load Balancer (ALB) | A load balancer from Elastic Load Balancing (ELB) that spreads web requests across targets. |
| Listener | The part of an ALB that waits on a port, such as HTTP 80, and forwards requests to a target group. |
| Target group | The list of places an ALB sends traffic to. With type `ip`, each entry is an IP address and port. |
| Health check grace period | How long ECS ignores failed load balancer health checks after a task starts. |
| Elastic network interface (ENI) | A virtual network interface in a subnet. It holds IP addresses and security groups. |
| Security group | A set of allow rules on an ENI. It acts as a virtual firewall. |
| DNS name | The web address AWS gives the ALB, such as `ECSDemo-1234567890.us-west-2.elb.amazonaws.com`. |
| Deregister | Mark a task definition revision as `INACTIVE`, so nobody can start new tasks from it. |

---

### 1. The goal and the pieces

Imagine you want a web site that anyone on the internet can open. You want it to run four copies for safety, and you do not want to look after any EC2 instances. That goal needs:

- One public address that spreads visitors across the copies: an ALB.
- A place to run the copies with no EC2 instances: a Fargate cluster.
- A recipe for one copy: a task definition.
- Something that keeps four copies running and tells the ALB about them: a service.

The site is plain nginx, the same web server as in [Lesson 11](11-launch-web-server-as-a-task.md). Everything runs in the `ECSDemo` VPC from [Lesson 9](09-configure-vpc-and-networking.md), in Oregon (`us-west-2`).

```mermaid
flowchart LR
    B["Browser<br/>on the internet"]
    subgraph VPC["VPC ECSDemo, us-west-2"]
        subgraph PUB["Public subnets 10.0.0.0/24 and 10.0.1.0/24"]
            ALB["ALB ECSDemo<br/>listener on port 80"]
            NAT["NAT gateway"]
        end
        subgraph PRI["Private subnets 10.0.2.0/24 and 10.0.3.0/24"]
            T1["Task ENI 10.0.2.41<br/>nginx"]
            T2["Task ENI 10.0.2.77<br/>nginx"]
            T3["Task ENI 10.0.3.15<br/>nginx"]
            T4["Task ENI 10.0.3.90<br/>nginx"]
        end
    end
    B --> ALB
    ALB --> T1 & T2 & T3 & T4
    T1 & T2 & T3 & T4 -.->|"pull image"| NAT
    NAT -.-> HUB["Docker Hub"]
    classDef box fill:#1f2937,stroke:#93c5fd,color:#f9fafb
    class B,ALB,NAT,T1,T2,T3,T4,HUB box
```

The solid arrows carry visitors' requests. The dotted arrows show each task pulling the nginx image on its way out to the internet.

**Important:** The ALB sits in the public subnets so the internet can reach it. The tasks sit in the private subnets, so the only way in is through the ALB.

---

### 2. Create the Application Load Balancer

The ALB's job is to give the site one fixed address and spread requests across the tasks. [Lesson 13](13-ecs-bridge-networks.md#4-how-the-load-balancer-finds-each-container) explains listeners and target groups.

#### Steps in the console

In the EC2 console, choose **Load Balancers**, then **Create load balancer**, then **Application Load Balancer**:

| Field | Value | Why |
|:---|:---|:---|
| Name | `ECSDemo` | You pick it again when you create the service |
| Scheme | Internet-facing | Visitors come from the internet |
| VPC | `ECSDemo` | The same VPC as the tasks |
| Availability Zones and subnets | Both AZs, `PublicSubnet1` and `PublicSubnet2` | The ALB needs a route to the internet gateway, and two AZs keep it up if one fails |
| Security group | `ECSALB` | It allows HTTP (TCP 80) from anywhere |

#### The temporary listener

The console form will not create the ALB without a listener, and that listener must forward to a target group. The real listener and target group come later, from the service (section 5). So you make throwaway ones:

1. **You** set a listener on HTTP port `85` and choose **Create target group**. A new browser tab opens.
2. **You** create target group `Temp`: target type **IP addresses**, HTTP port 80, VPC `ECSDemo`. Add any address, such as `10.0.0.23`, and choose **Include as pending below**.
3. **You** go back to the first tab, refresh the list, pick `Temp`, and choose **Create load balancer**.
4. **You** open `ECSDemo`, **Listeners and rules**, and delete the port 85 listener.
5. **You** open **Target groups** and delete `Temp`.

The AWS CLI does not need this workaround. `create-load-balancer` makes an ALB with no listener at all.

#### The same with the AWS CLI

```powershell
# 1. The ALB's security group: HTTP from anywhere
$alb_sg = aws ec2 create-security-group --region us-west-2 --group-name ECSALB `
  --description "HTTP from the internet to the ALB" --vpc-id vpc-0123456789abcdef0 `
  --query GroupId --output text                       # keep only the new group's ID
aws ec2 authorize-security-group-ingress --region us-west-2 --group-id $alb_sg `
  --protocol tcp --port 80 --cidr 0.0.0.0/0           # allow TCP 80 from any IPv4 address

# 2. The ALB in the two public subnets, with no listener yet
#   --scheme internet-facing : give it a public DNS name
aws elbv2 create-load-balancer --region us-west-2 --name ECSDemo --type application `
  --scheme internet-facing --subnets subnet-0aaaaaaaaaaaaaaa1 subnet-0aaaaaaaaaaaaaaa2 `
  --security-groups $alb_sg
```

---

### 3. Create the Fargate cluster

The cluster's job is to group the tasks and say where their compute comes from. With Fargate, AWS supplies that compute.

In the ECS console, choose **Clusters**, then **Create cluster**. Name it `ECSDemoFargate`, keep **AWS Fargate (serverless)** ticked under **Infrastructure**, and choose **Create**.

The console then links the `FARGATE` and `FARGATE_SPOT` capacity providers to the cluster. Compare that with the EC2 cluster in [Lesson 10](10-create-an-ecs-cluster.md):

| ECS on EC2 cluster | ECS on Fargate cluster |
|:---|:---|
| AWS CloudFormation builds an Auto Scaling group and a launch template | Nothing is built besides the cluster |
| EC2 instances start and join the cluster | No EC2 instances ever appear in your account |
| You patch and scale the instances | AWS patches and sizes the compute for each task |

```powershell
# Create the cluster and link both Fargate capacity providers, as the console does
#   --default-capacity-provider-strategy : tasks with no launch type go to regular Fargate
aws ecs create-cluster --region us-west-2 --cluster-name ECSDemoFargate `
  --capacity-providers FARGATE FARGATE_SPOT `
  --default-capacity-provider-strategy capacityProvider=FARGATE,weight=1
```

---

### 4. Register the task definition

The task definition's job is to describe one copy of the site. In ECS, choose **Task definitions**, then **Create new task definition**.

![The ECS console's Create task definition form with only AWS Fargate ticked under Launch type. Network mode is greyed out and fixed to awsvpc. Task size CPU and Memory are drop-down lists. This lesson sets them to 0.5 vCPU and 1 GB.](../images/section2-fargate-task-definition.png)

| Field | Value | Why |
|:---|:---|:---|
| Task definition family | `FargateWeb` | The name the service uses |
| Launch type | **AWS Fargate** only | Tasks may run only on Fargate |
| Network mode | `awsvpc`, greyed out | Fargate allows no other mode |
| CPU and Memory | 0.5 vCPU, 1 GB | The smallest pair that suits nginx with room to spare |
| Task role | None | nginx calls no AWS service |
| Container name and image | `WebServerFargate`, `nginx:latest` | The official nginx image from Docker Hub |
| Essential container | Yes | If nginx stops, ECS stops the task |
| Container port | 80, TCP | nginx listens on port 80 |

#### Task size is the bill

On Fargate, you pay for the CPU and memory you choose here, per second, while each task runs. You pay it even when nginx sits idle. 0.5 vCPU must be paired with 1 GB to 4 GB ([allowed pairs in Lesson 11](11-launch-web-server-as-a-task.md#ec2-versus-fargate-for-these-settings)).

Four tasks of 0.5 vCPU and 1 GB cost about $0.10 an hour together, or about $2.40 a day.

#### Roles

The task role is for your code to call AWS services, so nginx needs none. The console's **Task execution role** is different: ECS uses it to send logs to Amazon CloudWatch Logs. Log collection is on by default, so let the console create `ecsTaskExecutionRole` ([the two roles in Lesson 15](15-ecs-tasks-and-services.md#3-one-iam-role-for-each-task-definition)).

#### Ports: no host port to plan

With the `bridge` mode of [Lesson 13](13-ecs-bridge-networks.md), you chose static or dynamic host ports. Here each task has its own ENI and IP address, so four nginx copies can all use port 80. You still enter container port 80, because the service names that port when it registers each task with the ALB.

| Docker on your laptop | ECS on Fargate | Use it when |
|:---|:---|:---|
| `docker run -p 8080:80 nginx` maps a host port to the container port ([port mapping in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/03_DockerRun/02_PortMapping.md)) | `portMappings` lists only `containerPort: 80` | Fargate: each task's own IP address takes the place of a host port |

#### The same with the AWS CLI

You write `fargateweb-taskdef.json`; the AWS CLI reads it and sends it to ECS:

```text
C:\ecs-practice\
└── fargateweb-taskdef.json   <- you write it; the AWS CLI reads it
```

```jsonc
{
  "family": "FargateWeb",                     // the task definition's name
  "requiresCompatibilities": ["FARGATE"],     // may run only on Fargate
  "networkMode": "awsvpc",                    // required on Fargate
  "cpu": "512",                               // 0.5 vCPU for the whole task
  "memory": "1024",                           // 1 GB for the whole task
  "containerDefinitions": [
    {
      "name": "WebServerFargate",             // the service names this container
      "image": "nginx:latest",                // pulled from Docker Hub
      "essential": true,                      // if it stops, the task stops
      "portMappings": [ { "containerPort": 80, "protocol": "tcp" } ] // no hostPort
    }
  ]
}
```

Remove the `//` comments before you run the command, because the AWS CLI reads plain JSON. This version sends no logs, so it needs no task execution role.

```powershell
# Register revision 1 of FargateWeb in Oregon
aws ecs register-task-definition --region us-west-2 `
  --cli-input-json file://fargateweb-taskdef.json     # read every setting from the file
```

---

### 5. Create the service

The service's job is to keep four tasks running and keep the ALB's target group up to date. Open `ECSDemoFargate`, the **Services** tab, and choose **Create**.

#### Compute options

The form offers two ways to choose the compute, which are easy to mix up:

| Compute option | What it means | Use it when |
|:---|:---|:---|
| **Launch type**, `FARGATE` | Every task runs on regular Fargate | You want one simple choice |
| **Capacity provider strategy** | ECS splits tasks between providers by base and weight ([Lesson 7](07-intro-to-fargate.md#5-mixing-capacity-providers)) | You want to mix Fargate and Fargate Spot |

Choose **Launch type**, then **FARGATE**.

#### Deployment configuration

| Field | Value |
|:---|:---|
| Application type | Service |
| Family | `FargateWeb` |
| Service name | `FargateWebservers` |
| Desired tasks | 4 |

#### Networking

Each task gets its own ENI, so you choose where those ENIs go:

| Field | Value | Why |
|:---|:---|:---|
| VPC | `ECSDemo` | The same VPC as the ALB |
| Subnets | `PrivateSubnet1` and `PrivateSubnet2` only | Tasks must not be reachable except through the ALB |
| Security group | One that allows TCP 80 from `ECSALB` | Only the ALB may call the tasks |
| Public IP | Turned off | Private subnets have no route in from the internet, so a public IP is useless there |

**Important:** A VPC's default security group allows inbound traffic only from other members of the same group. The ALB uses `ECSALB`, so the default group blocks it unless someone added a rule for TCP 80. Create a group such as `FargateWebSG` with that rule instead.

#### Load balancing

| Field | Value | Why |
|:---|:---|:---|
| Load balancer type | Application Load Balancer | HTTP traffic |
| Load balancer | **Use an existing load balancer**, `ECSDemo` | Built in section 2 |
| Container | `WebServerFargate 80:80` | The container and port that receive traffic |
| Health check grace period | 30 seconds | nginx gets 30 seconds to start before failed health checks count |
| Listener | **Create new listener**, HTTP port 80 | Matches the `ECSALB` rule |
| Target group | **Create new target group**, `DemoFG`, HTTP | ECS creates it with target type `ip`, which `awsvpc` tasks need |

Without a grace period (the default is 0), a slow app can fail its first health checks. ECS would then stop it and start another, over and over.

#### Service auto scaling

Service Auto Scaling can change the desired count between a minimum and a maximum. It reacts to signals such as average CPU use or ALB requests per task, much like an Auto Scaling group adds EC2 instances. Leave it off here, so the service always keeps exactly four tasks.

#### Let's follow what happens after you choose Create

1. **ECS** saves the service with a desired count of 4. It sees 0 tasks running.
2. **The service scheduler** starts four tasks and spreads them across the two Availability Zones: two in each private subnet.
3. **ECS** creates one ENI per task, such as `10.0.2.41`, and attaches `FargateWebSG` to it.
4. **Each task** pulls `nginx:latest` through its own ENI. The private subnet's route table sends the request to the NAT gateway, which reaches Docker Hub ([Lesson 14](14-ecs-awsvpc-networks.md#4-how-awsvpc-tasks-reach-the-internet)).
5. **nginx** starts and listens on port 80. The task reaches `RUNNING`.
6. **ECS** registers each task's IP address and port, such as `10.0.2.41:80`, in `DemoFG`.
7. **The ALB** sends a health check to `/` on each target. For 30 seconds, ECS ignores any failures.
8. **The ALB** marks each target healthy after it passes, and starts sending it requests.

The service shows **Active** with four running tasks after two or three minutes.

```powershell
# The same service with the AWS CLI
# 0. The tasks' security group: TCP 80 only from the ALB's group ($alb_sg from section 2)
$task_sg = aws ec2 create-security-group --region us-west-2 --group-name FargateWebSG `
  --description "HTTP from the ALB to the Fargate tasks" --vpc-id vpc-0123456789abcdef0 --query GroupId --output text
aws ec2 authorize-security-group-ingress --region us-west-2 --group-id $task_sg `
  --protocol tcp --port 80 --source-group $alb_sg      # the source is a group, not an address range
# 1. A target group of type ip, because each awsvpc task has its own IP address
$tg = aws elbv2 create-target-group --region us-west-2 --name DemoFG --target-type ip `
  --protocol HTTP --port 80 --vpc-id vpc-0123456789abcdef0 --query "TargetGroups[0].TargetGroupArn" --output text
# 2. The port 80 listener on ECSDemo, forwarding every request to DemoFG
aws elbv2 create-listener --region us-west-2 --load-balancer-arn <ECSDemo ALB ARN> `
  --protocol HTTP --port 80 --default-actions "Type=forward,TargetGroupArn=$tg"
# 3. The service
#   --network-configuration : private subnets, the tasks' security group, no public IP
#   --load-balancers        : the target group, the container, and its container port
#   --health-check-grace-period-seconds : ignore failed health checks for the first 30 seconds
aws ecs create-service --region us-west-2 --cluster ECSDemoFargate --service-name FargateWebservers `
  --task-definition FargateWeb --desired-count 4 --launch-type FARGATE `
  --network-configuration "awsvpcConfiguration={subnets=[subnet-0bbbbbbbbbbbbbbb1,subnet-0bbbbbbbbbbbbbbb2],securityGroups=[$task_sg],assignPublicIp=DISABLED}" `
  --load-balancers "targetGroupArn=$tg,containerName=WebServerFargate,containerPort=80" `
  --health-check-grace-period-seconds 30
```

---

### 6. Test through the load balancer

In EC2, **Load Balancers**, select `ECSDemo` and copy its **DNS name**. Paste it into a new browser tab. The "Welcome to nginx!" page appears.

#### How the ALB spreads requests across the four tasks

The ALB's job is to share requests fairly among the tasks, and only among the healthy ones. It is like a host at a restaurant who seats each new guest at the next free table, but skips any table being cleaned.

Three things decide where a request goes:

| What decides | How it works |
|:---|:---|
| Which targets exist | The ECS service keeps `DemoFG` up to date. It registers each new task's IP address and port, and deregisters each stopped task. |
| Which targets are healthy | The ALB requests `/` from every target every 30 seconds by default. A target that fails its checks gets no new requests until it passes again. |
| Which healthy target is next | The target group's routing algorithm. The default is *round robin*: each target in turn. |

The ALB has a node in each of its two Availability Zones. By default, each node can send requests to targets in both zones (this is called *cross-zone load balancing*). So all four tasks share the load evenly.

You can change the algorithm on the target group's **Attributes** tab:

| Algorithm | Use it when |
|:---|:---|
| Round robin (default) | Requests take about the same time, as with nginx serving a page |
| Least outstanding requests | Some requests are slow, so a busy task should get fewer new ones |
| Weighted random | You want random spreading, optionally with automatic shifting away from failing targets |

**Important:** The ALB never finds tasks on its own. If a task is not in the target group, it gets no traffic, even when it is running. When a task stops, ECS deregisters it first and lets open requests finish ([draining in Lesson 13](13-ecs-bridge-networks.md#4-how-the-load-balancer-finds-each-container)).

#### Let's follow the request

1. **The browser** looks up `ECSDemo-1234567890.us-west-2.elb.amazonaws.com` and gets the ALB's public addresses.
2. **The browser** sends `GET /` on port 80. The internet gateway lets it into a public subnet.
3. **The `ECSALB` security group** allows TCP 80 from anywhere, so the ALB receives it.
4. **The port 80 listener** forwards it to `DemoFG`.
5. **The ALB** picks one healthy target, such as `10.0.3.15:80`. It sends the request over the VPC's local route.
6. **`FargateWebSG`** on that task's ENI allows TCP 80 from `ECSALB`, so the request reaches nginx.
7. **nginx** replies. The reply goes back through the ALB to the browser.

The next refresh may land on a different task. The page looks the same, because all four run the same image.

```powershell
# See the four targets and their health
aws elbv2 describe-target-health --region us-west-2 --target-group-arn $tg `
  --query "TargetHealthDescriptions[].[Target.Id,Target.Port,TargetHealth.State]" --output table
```

---

### 7. Look at the task ENIs

Fargate hides the compute, but not the network. Each task's ENI is a normal ENI in your VPC, the same kind an EC2 instance has.

In EC2, open **Network & Security**, then **Network interfaces**. Four ENIs have a description that starts with `arn:aws:ecs`. ECS created them, one per task. Open one to see:

| What you see | Example | Meaning |
|:---|:---|:---|
| Subnet | `PrivateSubnet2` | The private subnet that ECS chose |
| Security group | `FargateWebSG` | The rules from the service's networking settings |
| Private IPv4 address | `10.0.3.15` | The address the ALB sends requests to |
| Public IPv4 address | None, or one if Public IP was left on | Not reachable either way, because the subnet has no route from the internet |

Open the subnet's route table. It has the `local` route and a `0.0.0.0/0` route to the NAT gateway, but no route to the internet gateway. That is what makes it private.

```powershell
# List the task ENIs (wildcards work in filters)
aws ec2 describe-network-interfaces --region us-west-2 `
  --filters "Name=description,Values=arn:aws:ecs*" `
  --query "NetworkInterfaces[].[NetworkInterfaceId,SubnetId,PrivateIpAddress,Association.PublicIp]" --output table
```

---

### 8. Desired state and what happens when things fail

The service's job is not to start four tasks once. Its job is to keep four tasks running, whatever breaks.

#### Desired state

When you set **Desired tasks** to 4, you describe the goal, not the steps. That goal is the *desired state*. The *actual state* is how many tasks really run right now.

The service scheduler compares the two again and again, and closes any gap (this is called *reconciling*). Think of a thermostat. You set 21 degrees, and it switches the heating on or off whenever the room drifts away from 21.

| Running count | What the service scheduler does |
|:---|:---|
| Below 4 | Starts new tasks |
| Above 4 | Stops tasks, for example after you lower the desired count |
| Exactly 4 | Nothing; it keeps watching |

[Lesson 11](11-launch-web-server-as-a-task.md#desired-state-versus-actual-state) shows desired status and last status for a single task.

```powershell
# Compare the desired count with the running and pending counts
aws ecs describe-services --region us-west-2 --cluster ECSDemoFargate --services FargateWebservers `
  --query "services[0].[desiredCount,runningCount,pendingCount]" --output table
```

A task failing and an EC2 instance failing are easy to mix up. A task is one copy of the app. An EC2 instance is the compute that tasks run on, and only exists on ECS on EC2. Different parts of AWS repair each one.

#### Let's follow what happens when a task fails

The nginx container in one of the four `FargateWebservers` tasks crashes:

1. **ECS** sees that the essential container `WebServerFargate` stopped, so it stops the whole task.
2. **ECS** deregisters the task's IP address, such as `10.0.3.15:80`, from `DemoFG`. The ALB now sends requests to the other three tasks only.
3. **The service scheduler** sees 3 running tasks and a desired count of 4.
4. **The service scheduler** starts a new task. ECS gives it a new ENI and a new IP address, such as `10.0.3.122`.
5. **ECS** registers `10.0.3.122:80` in `DemoFG`. After the 30-second grace period and a passed health check, the ALB sends it requests.

Visitors see no outage, because the other three tasks keep serving the site. The same steps happen on ECS on EC2.

#### Let's follow what happens when an EC2 container instance fails

This only happens on ECS on EC2. Picture the same service on the `ECSDemo` cluster from [Lesson 10](10-create-an-ecs-cluster.md), with two tasks on each of two container instances. Instance B loses power:

1. **Instance B's two tasks** stop answering, and its ECS agent stops reporting to ECS.
2. **The ALB** sees both tasks fail their health checks, and stops sending them requests. The other two tasks carry the site.
3. **The ECS service** treats the two failing targets as unhealthy tasks. It replaces them by starting two new tasks on instance A, if instance A has room.
4. **The Auto Scaling group** sees that instance B failed its EC2 status checks. It terminates instance B and launches a replacement (next sub-section). ECS then marks instance B's old tasks as stopped.
5. **The new instance's ECS agent** registers with the cluster. ECS can now place tasks on it.

If instance A has no room, the two new tasks wait in `PROVISIONING` until a new instance joins.

**Important:** ECS replaces tasks, never EC2 instances. Only the Auto Scaling group brings back a lost instance. Without one, the cluster stays smaller for good ([Lesson 8](08-ec2-container-hosts.md#lets-follow-what-happens-when-a-whole-host-stops)).

#### How Auto Scaling restores container instances

The Auto Scaling group's job is to keep its desired capacity of healthy EC2 instances, such as 2. It does this with its own desired-state loop, one layer below the service's:

1. **The Auto Scaling group** checks each instance's health. By default it uses EC2 status checks, which catch failed hardware or a frozen operating system.
2. **The Auto Scaling group** marks a failing instance unhealthy and terminates it. It now has 1 instance and wants 2.
3. **The Auto Scaling group** launches a new instance from the launch template ([Lesson 12](12-modify-an-ecs-cluster.md#launch-template-versions)).
4. **The new instance** starts the ECS agent. The agent reads the cluster name from the instance's user data and registers it as a container instance.
5. **ECS** sees the new instance's free CPU and memory and can place waiting tasks on it.

With ECS managed scaling turned on, ECS also raises the group's desired capacity when tasks have no room ([Lesson 12](12-modify-an-ecs-cluster.md#two-layers-two-desired-numbers)).

| Layer | Desired number | Who restores it |
|:---|:---|:---|
| Tasks | The service's desired count | The ECS service scheduler |
| EC2 container instances | The Auto Scaling group's desired capacity | Amazon EC2 Auto Scaling |

#### On Fargate, there is no instance layer

On Fargate, the bottom row of that table does not exist. If the compute under a task fails, the task stops and the service replaces it, exactly as in the task trace. AWS also retires Fargate tasks now and then to apply security patches. It sends a notice to the AWS Health Dashboard first, and the service starts a replacement for each retired task.

---

### 9. How Fargate changes the capacity model

*Capacity* means the CPU and memory that tasks can run on. EC2 and Fargate supply it in different ways.

Think of a car park. On EC2, you build the car park in advance and pay for every space, filled or empty. On Fargate, a space appears the moment a car arrives, sized for that car, and you pay only while it is parked.

#### On EC2: a pool you build and fill

1. **You** choose an instance type and an Auto Scaling group size, such as two `t3.medium` instances.
2. **ECS** packs tasks onto the instances that have room, using the task's CPU and memory reservations.
3. **You** keep spare room, so new and replacement tasks have somewhere to go.
4. **Two layers** scale: Service Auto Scaling changes the task count, and the Auto Scaling group changes the instance count.

#### On Fargate: capacity for each task

1. **You** choose a task size, such as 0.5 vCPU and 1 GB, in the task definition.
2. **Fargate** supplies exactly that compute for each task when it starts. Each task runs in its own isolated environment, with its own kernel, and shares nothing with other tasks.
3. **Nobody** keeps spare room, because there is no pool to fill.
4. **One layer** scales: Service Auto Scaling changes the task count, and Fargate supplies compute for each new task.

| Question | ECS on EC2 | ECS on Fargate |
|:---|:---|:---|
| What do you size? | Instances, and then tasks | Tasks only |
| What sits idle? | Empty space on instances | Nothing outside the tasks |
| Who patches the compute? | You, by replacing instances | AWS |
| Use it when | Steady load that fills instances well, or you need GPUs or custom AMIs | Changing load, or you want no instance work |

**Important:** Fargate takes away the instances, not the sizing. A task that is too big costs money on every copy, every second it runs.

---

### 10. Clean up

Cleanup has an order, because some pieces depend on others. The cluster and the ALB can stay if you continue with the next lesson today.

| Step | Console | Why this order |
|:---|:---|:---|
| 1. Delete the service | ECS, `ECSDemoFargate`, **Services**, select `FargateWebservers`, **Delete service** | While it exists, the service restarts any task you stop |
| 2. Deregister, then delete the task definition | **Task definitions**, `FargateWeb`, deregister revision 1, then open **Inactive** and delete it | Only an `INACTIVE` revision can be deleted |
| 3. Delete the listener | EC2, `ECSDemo`, **Listeners and rules**, delete the port 80 listener | A target group in use by a listener cannot be deleted |
| 4. Delete the target group | EC2, **Target groups**, delete `DemoFG` | It has no targets once the service is gone |

**Warning:** An ALB bills for every hour it exists, about $0.54 a day plus traffic, even with no listeners. Delete it when you finish this group of lessons.

```powershell
# The same cleanup with the CLI
#   --force : delete the service without first scaling it to 0 tasks
aws ecs delete-service --region us-west-2 --cluster ECSDemoFargate --service FargateWebservers --force
aws ecs deregister-task-definition --region us-west-2 --task-definition FargateWeb:1   # becomes INACTIVE
aws ecs delete-task-definitions --region us-west-2 --task-definitions FargateWeb:1     # now it can be deleted
aws elbv2 delete-listener --region us-west-2 --listener-arn <port 80 listener ARN>
aws elbv2 delete-target-group --region us-west-2 --target-group-arn $tg
```

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "A Fargate cluster still needs an Auto Scaling group." | No EC2 instances or Auto Scaling group exist. Fargate supplies compute for each task. |
| "With `awsvpc`, I do not need a port mapping at all." | You still list container port 80. The service names it when it registers tasks in the target group. |
| "The default security group lets the ALB in." | It allows only members of the same group. Add a rule for TCP 80 from the ALB's group. |
| "A public IP on a task in a private subnet exposes it." | The subnet has no route from the internet, so nobody can reach it. It only adds cost. |
| "ECS replaces a failed EC2 instance." | ECS replaces tasks only. The Auto Scaling group replaces EC2 instances, and Fargate has no instances to replace. |
| "Stopping the tasks is enough cleanup." | The service starts new ones. Delete the service. |

---

### Test yourself

<details>
<summary>1. Why do the tasks go in private subnets while the ALB goes in public subnets?</summary>

The ALB must be reachable from the internet, so it needs subnets with a route to the internet gateway. The tasks should be reached only through the ALB. Private subnets have no route in from the internet, but the NAT gateway still lets the tasks pull their image.
</details>

<details>
<summary>2. All four targets in <code>DemoFG</code> stay unhealthy. Name two likely causes.</summary>

The tasks' security group does not allow TCP 80 from the ALB's security group. Or the target group has type `instance` instead of `ip`. A slow app with no grace period is a third cause.
</details>

<details>
<summary>3. On ECS on EC2, one of two container instances loses power. What repairs the tasks, and what repairs the instance?</summary>

The ECS service starts the lost tasks on the other instance, if it has room. The Auto Scaling group sees the failed status checks, terminates the instance, and launches a new one, whose agent joins the cluster. On Fargate, only the first part happens, because there is no instance layer.
</details>

<details>
<summary>4. You stop one of the four tasks by hand. What happens next?</summary>

The service sees three running tasks and a desired count of four. It starts a new task with a new ENI and IP address, and registers it in `DemoFG`.
</details>

You should be able to explain these without looking:

1. How the ALB picks a task for each request, and how it learns which tasks exist.
2. What desired state means, and the two desired-state loops on ECS on EC2.
3. What happens when a task fails, compared with when an EC2 container instance fails.
4. How Fargate changes the capacity model compared with ECS on EC2.

---

### Practical notes

#### Cost

- Four tasks of 0.5 vCPU and 1 GB cost about $2.40 a day. The ALB adds about $0.54 a day, and the NAT gateway about $1.08 a day.
- Each public IPv4 address costs $0.005 an hour. Four tasks with Public IP left on add about $0.48 a day for nothing.
- Pick the smallest task size that passes a load test ([right-sizing in Lesson 15](15-ecs-tasks-and-services.md#right-sizing)).

#### Security

- Let only the ALB's security group reach the tasks on TCP 80. Never open the tasks' group to `0.0.0.0/0`.
- Keep tasks in private subnets with Public IP turned off.

#### Real-world pitfalls

- A Fargate task in a private subnet with no NAT gateway or VPC endpoints cannot pull its image, so it never starts.
- Docker Hub limits anonymous image pulls per IP address. All tasks behind one NAT gateway share its IP address. In real projects, store images in Amazon ECR instead.
- Each task uses one IP address in its subnet. A `/24` subnet has 251 usable addresses, which limits how far a service can scale.

---

## My notes / practice

These tasks use the `ECSDemo` VPC from [Lesson 9](09-configure-vpc-and-networking.md) in `us-west-2`. Replace every `vpc-`, `subnet-`, `sg-`, and ARN value with your own.

**Warning:** The ALB, the NAT gateway, and four Fargate tasks together cost about $4 a day. Clean up the same day.

- [ ] **Build the whole setup.** Follow sections 2 to 5 in the console. Use a new security group `FargateWebSG` that allows TCP 80 only from `ECSALB`.
- [ ] **Test it.** Open the ALB's DNS name. Run `describe-target-health` and confirm four healthy targets in two subnets.
- [ ] **Watch the service heal.** Stop one task in the console. Within a minute, confirm a new task with a new private IP address appears in `DemoFG`.
- [ ] **Find the task ENIs.** Filter network interfaces by `arn:aws:ecs`. Note each one's subnet and whether it has a public IP.
- [ ] **Clean up:**
  1. Delete the `FargateWebservers` service.
  2. Deregister and delete `FargateWeb:1`.
  3. Delete the port 80 listener, then the `DemoFG` target group.
  4. If you are not continuing today, delete the `ECSDemo` ALB and the `ECSDemoFargate` cluster. Then delete `FargateWebSG` and `ECSALB`, and the network stack as in [Lesson 10](10-create-an-ecs-cluster.md#my-notes--practice).

  ```powershell
  # Steps 1 to 3 are the commands in section 10. Then:
  aws elbv2 delete-load-balancer --region us-west-2 --load-balancer-arn <ECSDemo ALB ARN>
  aws ecs delete-cluster --region us-west-2 --cluster ECSDemoFargate
  # Wait a few minutes for the task ENIs and ALB ENIs to disappear, then remove both groups
  aws ec2 delete-security-group --region us-west-2 --group-id <FargateWebSG ID>
  aws ec2 delete-security-group --region us-west-2 --group-id <ECSALB ID>
  ```

---

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 15: ECS Tasks and Services](15-ecs-tasks-and-services.md) | [Course index](../README.md) | Lesson 17 (notes not written yet) |
