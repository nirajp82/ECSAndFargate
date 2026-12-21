# Section 2 — ECS: summary

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 2:** ECS &nbsp;·&nbsp; **Covers:** Lessons 6 to 16

| Previous | Course | Lessons |
|:---|:---:|---:|
| [← Section 1 summary](../01-introduction/README.md) | [Course index](../README.md) | [First lesson: Intro to ECS →](06-intro-to-ecs.md) |

This page explains Section 2 in plain words, one goal at a time. Each goal starts with a short answer, then a picture, then the steps. The lessons linked at the end of each goal have the full detail. For every setting and number in one place, see the [full Section 2 refresher](refresher.md).

The pictures come from the AWS documentation and the lessons.

---

**Goals**

After this section, you should be able to:

1. [Explain what Amazon ECS does, and its main pieces.](#goal-1-what-amazon-ecs-does)
2. [Explain when to run your containers on EC2, and when on Fargate.](#goal-2-ec2-or-fargate)
3. [Explain how the network keeps your hosts hidden, but still lets them reach AWS.](#goal-3-the-network-around-the-cluster)
4. [Explain how traffic reaches a container: bridge mode or awsvpc mode.](#goal-4-how-traffic-reaches-a-container)
5. [Explain how an ECS service keeps tasks running behind a load balancer.](#goal-5-services-keep-your-app-running)
6. [Explain how the cluster gets more EC2 hosts when it needs them.](#goal-6-adding-and-removing-ec2-hosts)

Also on this page: [The whole journey in one story](#the-whole-journey-in-one-story), [Common mix-ups](#common-mix-ups), [Lessons in this section](#lessons-in-this-section).

---

### Goal 1: What Amazon ECS does

**Short answer:** Amazon Elastic Container Service (ECS) runs your containers for you. You tell it what to run and how many copies. ECS decides where each copy runs, keeps the right number running, and replaces any that fail.

Think of a restaurant manager. You hand over the recipe and say "keep three plates ready". The manager makes sure it happens, whoever is on shift.

![Amazon ECS architecture: an image in a registry, and an ECS cluster across two Availability Zones in a VPC, with container instances running the ECS agent and tasks](../images/section2-ecs-architecture.png)

*Source: AWS, Amazon ECS Developer Guide.*

#### The main pieces

| Piece | What it is, in plain words |
|:---|:---|
| Task definition | The recipe: which image, how much CPU and memory, which ports |
| Task | One running copy of the recipe: one container, or a few that run together |
| Service | Keeps a set number of tasks running, and replaces any that stop |
| Cluster | A named group of computing power where tasks run |
| Container instance | An EC2 instance that has joined the cluster, if you use EC2 |
| ECS agent | A small program on each container instance that takes orders from ECS |

**Important:** A task definition and a task are easy to mix up. The task definition is the recipe. The task is the dish made from it.

#### Step by step: running your app

1. You store your image in **Amazon ECR**.
2. You write a **task definition** that names the image.
3. You create a **service** that says "keep three tasks running".
4. ECS picks where each task runs, and starts it.
5. If a task stops, the service starts a new one.

#### Say it in your own words

"Amazon ECS runs my containers. I write a task definition, which is the recipe, and ECS runs tasks from it in a cluster. A service keeps the number of tasks I ask for running, and replaces any that fail."

Full lessons: [Lesson 6](06-intro-to-ecs.md), [Lesson 8](08-ec2-container-hosts.md), [Lesson 11](11-launch-web-server-as-a-task.md).

---

### Goal 2: EC2 or Fargate

**Short answer:** Your containers need computers to run on. With **EC2**, you get EC2 instances and look after them yourself. With **Fargate**, AWS looks after the computers, and you never see them. ECS works the same way with both.

Think of a car. EC2 is owning one: you choose it, service it, and pay for it even when parked. Fargate is a taxi: you say where to go, and you pay only for the trip.

![ECS layers: ways to give orders at the top, the ECS scheduler in the middle, and three capacity options at the bottom: EC2 instances, Fargate, and on-premises computers](../images/06-ecs-layers.png)

*Source: AWS, Amazon ECS Developer Guide.*

#### The difference

| | ECS on EC2 | ECS on Fargate |
|:---|:---|:---|
| Who looks after the computers | You: updates, sizes, how many | AWS |
| What you pay for | Each EC2 instance, busy or idle | Each task's CPU and memory, while it runs |
| GPUs and logging in to the host | Yes | No |
| Use it when | Load is steady, or you need GPUs or host access | You want no server work, or load goes up and down |

#### Paying less

| Option | How much cheaper | The catch |
|:---|:---|:---|
| Fargate Spot | Up to 70% | AWS can stop your task after a two-minute warning |
| Compute Savings Plan | Up to 50% on Fargate, 66% on EC2 | You promise a fixed spend for 1 or 3 years |

**Warning:** With a Savings Plan, you pay the promised amount for the whole term, even if you stop using it.

#### Say it in your own words

"With EC2, I run and look after the EC2 instances my tasks run on. With Fargate, AWS runs the computers, and I pay per task. I choose EC2 for steady load or GPUs, and Fargate when I want no server work. Fargate Spot is much cheaper, for tasks that can be stopped."

Full lessons: [Lesson 7](07-intro-to-fargate.md), [Lesson 16](16-fargate-demo.md).

---

### Goal 3: The network around the cluster

**Short answer:** Your EC2 hosts sit in **private subnets**, so nobody on the internet can reach them. They still need to reach Amazon ECS and Amazon ECR. A **NAT gateway** lets them call out, but lets nothing call in. Customers reach the app only through a **load balancer** in the public subnets.

Think of an office building. The front desk (the load balancer) is in the public lobby. The staff (the hosts) work upstairs, where visitors cannot walk in. Staff can still make outgoing phone calls (the NAT gateway).

![A VPC across two Availability Zones. Each has a public subnet with a NAT gateway and the load balancer, and a private subnet with servers in an Auto Scaling group](../images/09-vpc-private-subnets-nat.png)

#### The pieces

| Piece | Its job, in plain words |
|:---|:---|
| VPC (Virtual Private Cloud) | A logically isolated virtual network in your AWS account |
| Public subnet | A part of the VPC with a route to the internet |
| Private subnet | A part of the VPC with no route in from the internet |
| Internet gateway | The VPC's door to the internet |
| NAT gateway | Lets private hosts call out to the internet, but not be called |
| Security group | A set of rules that says which traffic may reach a resource |

#### Step by step: a host starts up

1. A new EC2 host starts in a private subnet. It has no public IP address.
2. Its ECS agent needs to contact Amazon ECS, which sits on the public internet.
3. The private subnet's route table sends the request to the NAT gateway.
4. The NAT gateway sends it out through the internet gateway, and the reply comes back the same way.
5. The host joins the cluster, and pulls images from Amazon ECR the same way.

**Important:** Without a NAT gateway (or VPC endpoints), a host in a private subnet never joins the cluster.

**Warning:** A NAT gateway costs about $0.045 per hour, plus about $0.045 per GB of data. Delete it when you stop practising.

#### Say it in your own words

"My hosts sit in private subnets, so the internet cannot reach them. A NAT gateway in a public subnet lets them call out to Amazon ECS and Amazon ECR. Customers reach the app only through the load balancer in the public subnets."

Full lessons: [Lesson 9](09-configure-vpc-and-networking.md), [Lesson 9a](09a-vpc-traffic-flows.md).

---

### Goal 4: How traffic reaches a container

**Short answer:** A task's **network mode** decides how traffic finds its container. In **bridge** mode, all containers share the host's one IP address, and port numbers tell them apart. In **awsvpc** mode, every task gets its own IP address, like its own phone line.

Think of a block of flats. In bridge mode, the building has one street address, and the flat number (the port) gets the letter to the right flat. In awsvpc mode, every flat has its own street address.

#### Bridge mode, with a fixed port

![One EC2 instance with one ENI. A Docker network bridge passes port 80 to one container](../images/13-static-port-mapping.png)

With a fixed port, such as 80, only **one** copy of the task fits on each host. A second copy would need port 80 too.

#### Bridge mode, with dynamic ports

![The same EC2 instance. Requests on ports 47760 and 47932 are passed through the bridge to two containers, both listening on port 80](../images/13-dynamic-port-mapping.png)

With dynamic ports, Docker picks a free host port for each copy, such as 47760 and 47932. Many copies fit on one host. A load balancer keeps track of which port belongs to which copy.

#### awsvpc mode

![One EC2 instance. The host has its own ENI, and each task has its own ENI and IP address, all on port 80](../images/14-awsvpc-task-enis.png)

Each task gets its own **elastic network interface (ENI)**, a virtual network interface with its own IP address. Every task can use port 80, and each can have its own security group.

#### Which to choose

| Mode | Use it when |
|:---|:---|
| Bridge, fixed port | A quick test, one copy per host |
| Bridge, dynamic ports | Many small tasks per EC2 host, behind a load balancer |
| awsvpc | Tasks need their own security rules, or run on Fargate |

**Important:** Fargate supports only awsvpc mode.

#### Say it in your own words

"In bridge mode, containers share the host's IP address, so ports tell them apart. A fixed port fits one copy per host, and dynamic ports fit many. In awsvpc mode, each task gets its own ENI and IP address, and its own security group. Fargate always uses awsvpc."

Full lessons: [Lesson 13](13-ecs-bridge-networks.md), [Lesson 14](14-ecs-awsvpc-networks.md).

---

### Goal 5: Services keep your app running

**Short answer:** A **service** keeps the number of tasks you asked for running. This number is called the *desired count*. If a task stops, the service starts a new one. The service also tells the **load balancer** about each task, so customers' requests reach only healthy tasks.

Think of a shift supervisor who must always have four people at the tills. If someone goes home sick, the supervisor calls in a replacement and tells the queue which till is open.

![Two Availability Zones with container instances running tasks behind ELB load balancers. The ECS agent on each instance talks to Amazon ECS](../images/08-ecs-agent-and-control-plane.png)

#### Standalone task or service

| | Standalone task | Service |
|:---|:---|:---|
| If a task stops | Nothing replaces it | A new task starts |
| Load balancer | Not connected | Each task is added to the load balancer |
| Use it when | A one-off job, such as a database update | A website or API that must stay up |

#### Step by step: a customer visits your site

1. A customer opens the load balancer's web address.
2. The **Application Load Balancer (ALB)** picks one healthy task from its list of targets.
3. The request reaches that task's container.
4. If a task fails, the service starts a new one and adds it to the ALB's list. The ALB stops sending requests to the failed one.

**Important:** With awsvpc mode, the load balancer's target group must use target type `ip`. With bridge mode, it uses `instance`.

#### Say it in your own words

"A service keeps my desired count of tasks running and replaces any that stop. It adds every task to the load balancer's target group, and the load balancer sends each request to a healthy task. I use a standalone task only for one-off jobs."

Full lessons: [Lesson 15](15-ecs-tasks-and-services.md), [Lesson 16](16-fargate-demo.md).

---

### Goal 6: Adding and removing EC2 hosts

**Short answer:** With EC2, your tasks need enough hosts to run on. An **Auto Scaling group** starts and stops those EC2 instances. With **managed scaling** turned on, ECS tells the group when to add or remove hosts. (With Fargate, none of this applies: AWS supplies the computers.)

Think of a car park. The Auto Scaling group opens or closes parking levels. ECS watches how many cars are coming, and tells it when to open another level.

#### The group's three numbers

| Number | What it means |
|:---|:---|
| Desired | How many hosts run right now |
| Minimum | The group never goes below this |
| Maximum | The group never goes above this |

#### Step by step: tasks need more room

1. You ask for more tasks than the current hosts can hold.
2. The extra tasks wait, in the `PROVISIONING` state.
3. ECS sees the waiting tasks, and raises the Auto Scaling group's desired number.
4. The group starts new EC2 instances. Each instance's ECS agent joins the cluster.
5. ECS places the waiting tasks on the new hosts. This takes a few minutes.

#### Good to know

- ECS changes only the **desired** number. To let it scale down to zero hosts, set the **minimum** to 0 yourself.
- A minimum of 0 saves money when idle, but the first task waits minutes for a host to start.
- Changing the **launch template** (for example, a smaller instance type) affects only new hosts. Running hosts keep their old settings.

**Warning:** Idle EC2 hosts cost money all day. Two `t3.large` hosts cost about $4 per day in `us-west-2`.

#### Say it in your own words

"With EC2, an Auto Scaling group runs my hosts. With managed scaling, ECS raises or lowers the group's desired number when tasks need more or less room. Setting the minimum to 0 lets a quiet cluster cost nothing for hosts, but new tasks then wait for hosts to start."

Full lessons: [Lesson 6](06-intro-to-ecs.md), [Lesson 10](10-create-an-ecs-cluster.md), [Lesson 12](12-modify-an-ecs-cluster.md).

---

### The whole journey in one story

1. You push your web API image to **Amazon ECR**.
2. You build a **VPC** with public and private subnets, an internet gateway, and a NAT gateway.
3. You create an **ECS cluster**. With EC2, an **Auto Scaling group** starts hosts in the private subnets. With **Fargate**, no hosts are needed.
4. Each EC2 host's **ECS agent** calls out through the NAT gateway and joins the cluster.
5. You write a **task definition**: the image, CPU and memory, port 80, and awsvpc mode.
6. You create a **service** with a desired count of 4, connected to an **Application Load Balancer**.
7. ECS starts four tasks. Each gets its own ENI and IP address, and the service adds each to the load balancer.
8. Customers open the load balancer's address. Each request goes to a healthy task.
9. A task dies. The service starts a new one, and the load balancer sends traffic to it.
10. More tasks are needed than the hosts can hold. With EC2, managed scaling adds hosts. With Fargate, AWS just runs the extra tasks.

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "A task definition is a running app." | It is only the recipe. A task is the running copy. |
| "A standalone task restarts if it stops." | Only a service replaces stopped tasks. |
| "With ECS, I never look after servers." | Only with Fargate. With EC2, you patch and size the instances. |
| "Fargate is always cheaper than EC2." | EC2 is often cheaper for steady load. Fargate wins for spiky load and saves server work. |
| "A route to the internet gateway lets the internet in." | A route only sends traffic out. Coming in also needs a public IP and security group rules. |
| "My host is in a private subnet, so it can't reach ECS." | It can, through a NAT gateway or VPC endpoints. Without either, it never joins the cluster. |

---

### Lessons in this section

| # | Lesson | Goals it covers |
|:---:|:---|:---|
| 6 | [Intro to ECS](06-intro-to-ecs.md) | 1, 6 |
| 7 | [Intro to Fargate](07-intro-to-fargate.md) | 2 |
| 8 | [EC2 Container Hosts](08-ec2-container-hosts.md) | 1 |
| 9 | [Configure VPC and Networking for ECS with CloudFormation](09-configure-vpc-and-networking.md) | 3 |
| 9a | [Extra: How traffic moves in a VPC](09a-vpc-traffic-flows.md) | 3 |
| 10 | [Demo: Create an ECS Cluster](10-create-an-ecs-cluster.md) | 6 |
| 11 | [Demo: Launch Web Server as a Task in ECS and Test](11-launch-web-server-as-a-task.md) | 1, 4 |
| 12 | [Demo: Modify an ECS Cluster](12-modify-an-ecs-cluster.md) | 6 |
| 13 | [ECS Bridge Networks](13-ecs-bridge-networks.md) | 4 |
| 14 | [ECS AWSVPC Networks](14-ecs-awsvpc-networks.md) | 4 |
| 15 | [ECS Tasks and Services](15-ecs-tasks-and-services.md) | 5 |
| 16 | [Demo: Fargate](16-fargate-demo.md) | 2, 5 |

---

| Previous | Course | Lessons |
|:---|:---:|---:|
| [← Section 1 summary](../01-introduction/README.md) | [Course index](../README.md) | [First lesson: Intro to ECS →](06-intro-to-ecs.md) |
