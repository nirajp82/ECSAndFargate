# Lesson 21 — What is EKS?

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 3:** Introduction to EKS &nbsp;·&nbsp; **Completed:** November 28, 2026

| Previous | Course | Next |
|:---|:---:|---:|
| Lesson 20 (notes not written yet) | [Course index](../README.md) | Lesson 22 (notes not written yet) |

---

**On this page**

| Section | What it covers |
|:---|:---|
| [Revision summary](#revision-summary) | The whole lesson on one screen |
| [Words to know](#words-to-know) | Every term, in plain words |
| [1. What is EKS?](#1-what-is-eks) | Kubernetes, its three jobs, and what EKS adds |
| [2. How EKS works: the big picture](#2-how-eks-works-the-big-picture) | The two halves of a cluster: control plane and data plane |
| [3. The control plane, step by step](#3-the-control-plane-step-by-step) | The four parts that decide, and where EKS runs them |
| [4. The data plane, step by step](#4-the-data-plane-step-by-step) | The parts that run your containers, and who runs the worker nodes |
| [5. What AWS manages and what you manage](#5-what-aws-manages-and-what-you-manage) | Why a company pays for EKS when Kubernetes is free |
| [6. High availability across Availability Zones](#6-high-availability-across-availability-zones) | How EKS survives a lost zone, and your part |
| [7. Putting it together: follow one deployment](#7-putting-it-together-follow-one-deployment) | Every part working together, from your command to running containers |
| [Common mix-ups](#common-mix-ups) | Wrong ideas beginners often have |
| [Test yourself](#test-yourself) | Four quiz questions |
| [Practical notes](#practical-notes) | Cost, limits, and pitfalls |
| [My notes / practice](#my-notes--practice) | Hands-on tasks and cleanup |

---

### Revision summary

#### What EKS is

*Kubernetes* is free software that keeps your containers running across many EC2 instances. It has a "brain" that decides what runs where, called the *control plane*. Amazon Elastic Kubernetes Service (Amazon EKS) is an AWS service that runs this brain for you.

#### What Kubernetes does for you

| Job | What happens |
|:---|:---|
| Placement | It puts each container on an EC2 instance with enough free CPU and memory. |
| Failover | It starts a replacement when a container or a whole EC2 instance dies. |
| Scaling | It adds or removes copies when you change the count, or when load changes. |

You say what you want, such as "three copies of my web API". Kubernetes compares that with what is running and fixes any difference, again and again.

#### The two halves of a cluster

| | Control plane | Data plane (worker nodes) |
|:---|:---|:---|
| Job | Stores what you want and makes every decision | Runs your containers |
| Parts | API server, etcd, scheduler, controller manager | kubelet, container runtime, kube-proxy |
| Where in EKS | An AWS-owned account | EC2 instances in your VPC, or Fargate |

If the control plane is unreachable, running containers keep running. Nothing new starts, and nothing failed is replaced, until it returns.

#### Who runs what in EKS

| AWS runs | You run |
|:---|:---|
| The API servers and etcd | Your apps and their security |
| Control plane patching, scaling, and repair | The VPC, subnets, and security groups |
| The control plane upgrade, when you start it | The choice of when to upgrade |
| Worker nodes, only in Auto Mode or Fargate | Worker nodes, with self-managed nodes or managed node groups |

#### When to use each worker node option

| Choice | Use it when | Example |
|:---|:---|:---|
| Self-managed nodes | You need full control of the EC2 instance, its AMI, and its OS | A hardened image your security team requires |
| Managed node groups | You want to pick instance types, but not patch nodes by hand | A team that tunes instance sizes for cost |
| Auto Mode | You want AWS to launch, patch, scale, and replace the nodes | A small team that only wants to deploy apps |
| Fargate | Each pod should get its own AWS-run compute, with no nodes | Small, bursty web services that need no GPUs |

#### High availability and cost

- The EKS control plane has at least two API server instances and three etcd instances, across three Availability Zones.
- All of them work at once. etcd keeps working while two of its three members agree.
- Your worker nodes are your job. Put them in at least two Availability Zones.
- Auto Mode nodes run Bottlerocket, live at most 21 days, and allow no SSH access. Auto Mode adds a fee per EC2 instance.
- Each cluster costs $0.10 per hour (about $73 a month) on standard support. Standard support lasts 14 months after EKS releases a version. After that, extended support costs $0.60 per hour.

#### Key takeaways

- **A manager asks why to pay for EKS when Kubernetes is free.** The fee buys a patched control plane spread across three zones. Running that yourself needs people and on-call time that cost far more than $73 a month.
- **A teammate says an Availability Zone outage will take the cluster down.** The control plane keeps working with one zone lost. Your apps survive only if your worker nodes are also spread across zones.
- **A new team with no Kubernetes experience asks which node option to use.** Start with Auto Mode, so AWS runs the nodes. Move to managed node groups or self-managed nodes only when you need more control.

---

### Words to know

| Term | Plain meaning |
|:---|:---|
| Kubernetes | Free, open-source software that runs and manages containers across many computers. |
| Horizontal pod autoscaling | Kubernetes adding or removing pods by itself, based on how busy they are. |
| Pod | The smallest thing Kubernetes runs: one or more containers that start and stop together. Lesson 26 covers pods. |
| Desired state | What you asked for, such as "three pods of my web API". |
| Cluster | One Kubernetes setup: a control plane plus the worker nodes it manages. |
| Control plane | The half of a cluster that stores the desired state and makes decisions. It runs none of your containers. |
| Data plane | The half of a cluster that runs your pods. It is made of worker nodes. |
| Worker node | One computer in the data plane, usually an EC2 instance. |
| API server | The control plane's front door. Every request goes through it. |
| etcd | The control plane's database. It holds the desired state and the current state. |
| Scheduler | The control plane part that picks a worker node for each new pod. |
| Controller manager | The control plane part that spots gaps between desired and real state, and asks for fixes. |
| kubelet | An agent on each worker node. It asks the API server what to run, and starts it. |
| Container runtime | The program on a worker node that actually starts and stops containers. EKS uses containerd. |
| kube-proxy | A program on each worker node that sets network rules so traffic reaches the right pod. |
| API server endpoint | The URL EKS gives each cluster. kubectl and the worker nodes send every request to it. |
| kubectl | The command-line tool you use to talk to the API server. [Lesson 24](24-install-kubectl-and-eksctl.md) installs it. |
| Availability Zone (AZ) | One or more separate data centers inside an AWS Region, with their own power and network. |
| Quorum | A majority of etcd members, here two of three. etcd saves changes only while a quorum agrees. |
| Self-managed nodes | Worker nodes on EC2 instances that you launch, patch, and scale yourself. |
| Draining | Moving pods off a worker node before you stop it, so the app keeps running. |
| Managed node group | EC2 worker nodes in your account that EKS creates and updates for you. |
| Auto Mode | An EKS setting where AWS launches, patches, scales, and replaces the worker nodes. |
| Bottlerocket | A small, locked-down Linux made by AWS for running containers. Auto Mode nodes use it. |

---

### 1. What is EKS?

Imagine you built `MyWebApi`, a .NET web API, into a container image ([Docker images in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/04_DockerImage/04_01_Introduction.md)). Customers use it all day. You want three copies running at all times, on different EC2 instances. If one copy dies at 3 a.m., a new one should start without you.

Doing this by hand means three jobs: choosing where each copy runs, replacing dead copies, and changing how many run. Software that does these jobs for you is called a *container orchestrator*. Kubernetes is the most widely used one.

Think of a restaurant. Kubernetes is the restaurant's manager. You hand the manager an order, and the manager makes sure it gets cooked, whoever is on shift.

#### Placement: where does each copy run?

Placement's job is to put each copy on an EC2 instance that has room for it.

1. You say each `MyWebApi` copy needs 0.5 vCPU and 512 MiB of memory.
2. Kubernetes looks at each EC2 instance in the cluster and its free CPU and memory.
3. It skips any instance without that much room, and picks one that has it.

#### Failover: who replaces a dead copy?

Failover's job is to replace whatever dies.

1. At 3 a.m., one EC2 instance crashes. It takes one `MyWebApi` copy with it.
2. Kubernetes sees two copies running, but you asked for three.
3. It starts a new copy on another healthy EC2 instance. Nobody is woken up.

#### Scaling: how do you get more copies?

Scaling's job is to change how many copies run.

1. A sale starts, and you want six copies instead of three. You change one number.
2. Kubernetes sees six wanted and three running. It starts three more.
3. After the sale, you change it back. Kubernetes stops three.

Kubernetes can also change the count by itself. It watches how busy the copies are, such as their CPU use, and adds or removes copies. This is called *horizontal pod autoscaling* (a later lesson).

#### The one loop behind all three jobs

**Important:** Placement, failover, and scaling are not three separate features. They all come from one loop that never stops.

```mermaid
flowchart TD
    want["What you asked for<br/>3 copies of MyWebApi"] --> compare{"How many copies<br/>are running?"}
    compare -- "Fewer than 3<br/>(one died)" --> start["Start new copies<br/>on instances with room"]
    compare -- "More than 3<br/>(you lowered the count)" --> stop["Stop the extra copies"]
    compare -- "Exactly 3" --> wait["Do nothing"]
    start --> compare
    stop --> compare
    wait --> compare
    style want fill:#1e3a5f,stroke:#5b9bd5,color:#ffffff
    style start fill:#2d4a2d,stroke:#7fbf7f,color:#ffffff
    style stop fill:#5a3a1e,stroke:#d5a05b,color:#ffffff
```

What you asked for is called the *desired state*. Kubernetes keeps making the real state match it.

#### What EKS adds

Kubernetes is free to download. The hard part is running its "brain", the control plane, safely all day. Amazon EKS is an AWS service that runs the control plane for you. You still decide what to run. Section 5 lists exactly who manages what.

In the restaurant, EKS is like renting a restaurant that comes with an experienced manager. You decide the menu. You do not hire, train, or cover for the manager.

#### ECS and EKS side by side

If you know ECS, you already know the idea. The ECS service scheduler does the same three jobs for tasks ([Lesson 15](../02-ecs/15-ecs-tasks-and-services.md)).

| | Amazon ECS | Amazon EKS |
|:---|:---|:---|
| Orchestrator | AWS's own design | Kubernetes, the open-source standard |
| What you run | Tasks, from a task definition | Pods, from a Kubernetes manifest (a YAML file) |
| Control plane cost | Free | $0.10 per cluster per hour |
| Use it when | You only run on AWS and want the simplest setup | You already use Kubernetes, or need the same setup on other clouds or on-premises |

---

### 2. How EKS works: the big picture

Every EKS cluster has two halves. The *control plane* decides. The *data plane* does the work.

**Important:** "Data plane" and "worker nodes" mean the same thing. The data plane is simply all of the worker nodes together.

In the restaurant, the control plane is the manager in the office. The data plane is the kitchen, and each worker node is one cook's station. The manager never cooks. The cooks never decide the menu.

| | Control plane | Data plane |
|:---|:---|:---|
| Its job | Store what you want, and decide what runs where | Run your containers |
| Its parts | API server, etcd, scheduler, controller manager | Worker nodes, each with a kubelet, a container runtime, and kube-proxy |
| Where it lives in EKS | An AWS-owned account and VPC | EC2 instances in your VPC, or Fargate |
| Who runs it in EKS | AWS, always | You or AWS, depending on the node option (section 4) |

This diagram shows where each half lives, and how they talk.

```mermaid
flowchart LR
    you["You<br/>kubectl on your laptop"]
    subgraph awsacct["AWS-owned account: control plane"]
        api["API server"]
        etcd[("etcd<br/>cluster state")]
        sch["Scheduler"]
        cm["Controller manager"]
        sch --> api
        cm --> api
        api --> etcd
    end
    subgraph yourvpc["Your account, your VPC: data plane"]
        subgraph n1["Worker node 1 (EC2 instance)"]
            k1["kubelet"] --> p1["MyWebApi pod"]
        end
        subgraph n2["Worker node 2 (EC2 instance)"]
            k2["kubelet"] --> p2["MyWebApi pod"]
        end
    end
    you -- "API server endpoint" --> api
    k1 --> api
    k2 --> api
    style awsacct fill:#1e3a5f,stroke:#5b9bd5,color:#ffffff
    style yourvpc fill:#2d4a2d,stroke:#7fbf7f,color:#ffffff
```

Every arrow points at the API server. The parts never talk to each other directly. They all read and write through the API server, and only the API server touches etcd.

---

### 3. The control plane, step by step

The control plane's job is to remember what you want and decide how to make it happen. It has four parts. Each one does a single job.

#### API server: the front door

The API server's job is to receive every request and check that the sender is allowed to make it.

When you ask for three `MyWebApi` pods, your request goes to the API server. So do the kubelets' questions, and the scheduler's choices. In the restaurant, the API server is the manager's front desk. Every order and every report passes through it.

#### etcd: the order book

etcd's job is to store the cluster's state. It holds two lists: what you asked for (the desired state), and what is really running (the current state).

For `MyWebApi`, etcd holds "3 pods wanted" and "2 pods running on node 1, 1 pod running on node 2". In the restaurant, etcd is the manager's order book.

#### Scheduler: picks a worker node

The scheduler's job is to choose a worker node for each new pod. It does not start the pod.

It looks for nodes with enough free CPU and memory, as in Placement (section 1). It records its choice through the API server, such as "pod 3 goes on node 2".

#### Controller manager: spots the gaps

The controller manager's job is to keep comparing the desired state with the current state. When they differ, it asks the API server for a fix.

If etcd says "3 wanted, 2 running", the controller manager asks for one more pod. This is the loop from section 1. In the restaurant, the controller manager is the manager checking the order book against the plates going out.

#### Where the EKS control plane lives

Each EKS cluster gets its own control plane. It is not shared with other clusters or other AWS accounts. It runs in an AWS-owned account and VPC, so you never see its EC2 instances.

You and your worker nodes reach it through the cluster's *API server endpoint*, a URL that EKS gives each cluster. EKS also places elastic network interfaces (ENIs) in subnets you choose. The control plane uses these ENIs to reach the kubelets on your worker nodes.

After EKS creates a cluster, its page in the EKS console (EKS, **Clusters**, then the cluster name) shows the control plane's details. Account details are blacked out below.

![EKS console overview of a new Auto Mode cluster: status Active, Kubernetes version 1.34, standard support period, API server endpoint, cluster IAM role, EKS Auto Mode enabled, and control plane scaling tier Standard](../images/21-eks-cluster-overview.png)

| Field | What it means |
|:---|:---|
| Status: Active | The control plane is running and accepts requests. The $0.10 hourly fee runs from now. |
| Support period | The date standard support for this Kubernetes version ends. After it, the fee rises to $0.60 per hour unless you upgrade. |
| API server endpoint | The URL that kubectl and your worker nodes send every request to. |
| Cluster IAM role ARN | The IAM role the control plane uses to act in your account. |
| EKS Auto Mode: Enabled | AWS runs the worker nodes (section 4). The Node IAM role next to it is what each node uses. |
| Control plane scaling tier: Standard | EKS grows the control plane as needed. Paid *provisioned* tiers keep a larger minimum size for very busy clusters. |

You can see the same details from the AWS CLI:

```powershell
# Ask EKS for the cluster's status, version, and API server endpoint
#   --name      the cluster name
#   --region    the Region the cluster lives in
#   --query     keep only these fields from the long JSON answer
aws eks describe-cluster --name demo-auto --region us-west-2 --query "cluster.{status:status,version:version,endpoint:endpoint}"
```

#### What if the control plane is unreachable?

**Important:** Your app does not stop. Each kubelet keeps its containers running without the control plane.

What stops is every change. New pods do not start, and failed pods are not replaced, until the control plane is back. In the restaurant, the cooks keep cooking the orders they have. Nobody takes new orders.

---

### 4. The data plane, step by step

The data plane's job is to run your pods. It is made of worker nodes. In EKS, a worker node is usually an EC2 instance in your VPC. With Fargate, AWS runs each pod on its own compute, and you see no node at all.

Each worker node runs three programs.

#### kubelet: the station chief

The kubelet's job is to make sure its node runs the pods the control plane assigned to it.

1. The kubelet asks the API server: "Which pods belong on this node?"
2. It sees a new `MyWebApi` pod assigned to it.
3. It tells the container runtime to start the container.
4. It reports the pod's health back to the API server, again and again.

The kubelet plays the same role as the ECS container agent on an ECS container instance.

#### Container runtime: starts the containers

The container runtime's job is to pull the image and start or stop the containers. In EKS, the runtime is *containerd*. It does what `docker run` does on your laptop.

#### kube-proxy: routes the traffic

kube-proxy's job is to set network rules on the node, so traffic for `MyWebApi` reaches one of its pods. A later lesson covers Kubernetes networking.

#### Who runs the worker nodes?

EKS always runs the control plane. The worker nodes are a separate choice, with four options. The two ends of the range are self-managed nodes and Auto Mode.

##### Self-managed nodes: you do it all

With self-managed nodes, you run the EC2 instances yourself. You:

- Create an EC2 Auto Scaling group, choose the AMI, and join the instances to the cluster.
- Patch the OS and roll out new AMIs.
- Move pods off a node before you stop it. This is called *draining*.
- Can connect to each instance with SSH.

##### Auto Mode: AWS does it all

With Auto Mode, AWS runs the worker nodes for you. AWS:

- Picks an instance type and launches an EC2 instance when pods need room. It removes the instance when it is empty.
- Runs each node on Bottlerocket, with a read-only root file system.
- Patches nodes by replacing them. A node lives at most 21 days, and you can lower that.
- Also runs pod networking, cluster DNS, load balancers, and block storage, which you would otherwise install as add-ons.

The nodes are still EC2 instances in your account. But you cannot connect to them with SSH or Session Manager.

**Important:** Auto Mode is not free on top of EC2. You pay for the EC2 instances plus an Auto Mode fee for each instance.

##### Self-managed nodes versus Auto Mode

| | Self-managed nodes | Auto Mode |
|:---|:---|:---|
| Who launches and removes nodes | You | AWS, when pods need room |
| Who picks the AMI and OS | You | AWS (Bottlerocket) |
| Who patches nodes | You, then you drain and replace them | AWS, by replacing nodes within 21 days |
| Networking, DNS, storage add-ons | You install and update them | AWS runs them |
| SSH access | Yes | No |
| Cost | EC2 instances only | EC2 instances plus an Auto Mode fee per instance |
| Use it when | You need a custom AMI, OS settings, or SSH access | You want to focus on apps and let AWS run the nodes |

##### The options in between

- **Managed node groups:** You pick the instance types and the number of nodes. EKS creates the EC2 instances in an Auto Scaling group in your account. When you start an update, EKS drains each old node and replaces it.
- **Fargate:** AWS runs each pod on its own isolated compute. There are no nodes for you to see or patch.

**Important:** A managed node group keeps the number of nodes you set. To add nodes when pods are waiting for room, you install a node autoscaler, such as Cluster Autoscaler or Karpenter.

##### Choosing an option

```mermaid
flowchart TD
    q1{"Do you need a custom AMI,<br/>OS settings, or SSH access?"}
    q1 -- Yes --> q2{"Do you want EKS to<br/>handle node updates?"}
    q2 -- Yes --> mng["Managed node groups"]
    q2 -- "No, I need full control" --> self["Self-managed nodes"]
    q1 -- No --> q3{"Should each pod get its own<br/>compute, with no nodes at all?"}
    q3 -- Yes --> fg["Fargate"]
    q3 -- No --> auto["Auto Mode"]
    style auto fill:#2d4a2d,stroke:#7fbf7f,color:#ffffff
    style mng fill:#1e3a5f,stroke:#5b9bd5,color:#ffffff
    style self fill:#5a3a1e,stroke:#d5a05b,color:#ffffff
    style fg fill:#4a2d4a,stroke:#bf7fbf,color:#ffffff
```

This mirrors ECS. Self-managed nodes are like ECS container instances on EC2. EKS on Fargate is like ECS on Fargate ([Lesson 7](../02-ecs/07-intro-to-fargate.md)).

#### What the console asks for

When you create a cluster in the EKS console (EKS, **Clusters**, **Create cluster**), **Quick configuration (with EKS Auto Mode)** is the default. It asks for only six things.

![EKS console Configure cluster page with Quick configuration (with EKS Auto Mode) selected, showing the Name, Kubernetes version, Cluster IAM role, Node IAM role, VPC, and Subnets fields](../images/21-eks-create-cluster-auto-mode.png)

| Field | What it means |
|:---|:---|
| Name | The cluster's name. You cannot change it later. |
| Kubernetes version | The version the control plane runs. Pick the newest one, so standard support lasts longest. |
| Cluster IAM role | The IAM role the control plane uses to manage AWS resources, such as EC2 instances. You cannot change it later. |
| Node IAM role | The IAM role each worker node uses to join the cluster and pull images. |
| VPC | Your VPC, where the worker nodes run. |
| Subnets | Where EKS places the control plane's ENIs, and where nodes can run. Pick at least two Availability Zones. |

**Custom configuration** shows every setting. It lets you turn Auto Mode off and add node groups later.

---

### 5. What AWS manages and what you manage

Kubernetes is free. So why would a company pay for EKS? Because running the control plane yourself is hard, constant work.

#### What running the control plane yourself takes

Without EKS, your team runs Kubernetes on its own EC2 instances. The team must:

- Run at least three etcd members across Availability Zones, and back them up.
- Run several API server instances behind a load balancer.
- Patch and upgrade every control plane part, in the right order, with no downtime.
- Watch it day and night, and fix it when an instance fails.

#### Who manages what

| Piece | Self-managed Kubernetes | Amazon EKS |
|:---|:---|:---|
| API servers and etcd | You | AWS |
| Control plane patching and scaling | You | AWS |
| Replacing failed control plane instances | You | AWS |
| Kubernetes version upgrades | You | You choose when; AWS upgrades the control plane |
| Worker nodes | You | Depends on the node option (section 4) |
| VPC, subnets, security groups | You | You |
| Your apps, their security, and monitoring | You | You |
| Use it when | You need full control, or must run where EKS is not available | You want Kubernetes without running its control plane |

The fee is $0.10 per cluster per hour, about $73 a month. One engineer's on-call time costs far more. With EKS, your team spends its time on apps, not on etcd backups.

---

### 6. High availability across Availability Zones

High availability means the cluster keeps working when part of AWS fails. EKS builds the control plane this way from the start. You do not turn anything on.

In the restaurant, imagine the order book kept in three copies, in three buildings. Any two copies that agree are enough to keep taking orders.

#### How the control plane is spread

EKS runs at least two API server instances and three etcd instances. They sit in three Availability Zones in one Region. All of them work at the same time.

**Important:** This is one control plane spread across three zones. It is not three control planes waiting to take over from each other.

#### How the parts notice a failure

- **API servers:** The API server endpoint sends each request only to a healthy API server instance. kubectl and your nodes always use the same URL.
- **etcd:** The three members keep sending each other small "I am alive" messages, called *heartbeats*. One member leads. If the leader goes silent, the other two elect a new one. etcd saves a change only when a majority (a *quorum*) agrees.
- **AWS:** EKS watches every control plane instance. It replaces a failed one, in another zone if needed.

#### Let's follow what happens when one Availability Zone fails

1. Zone A goes down. One API server instance and one etcd member go with it.
2. The API server endpoint stops sending requests to the lost API server. An API server in another zone answers them.
3. Two of the three etcd members still run. Two is a majority, so etcd keeps saving changes.
4. EKS launches replacement instances, in a healthy zone if needed.
5. Your kubectl commands work throughout, with the same endpoint URL.

```mermaid
flowchart LR
    subgraph before["Before: all three zones healthy"]
        direction TB
        x1["AZ a: API server, etcd"]:::ok
        x2["AZ b: API server, etcd"]:::ok
        x3["AZ c: etcd"]:::ok
    end
    subgraph after["After: AZ a fails"]
        direction TB
        y1["AZ a: lost"]:::bad
        y2["AZ b: API server answers,<br/>etcd votes"]:::ok
        y3["AZ c: etcd votes<br/>2 of 3 is a majority"]:::ok
    end
    before --> after
    classDef ok fill:#2d4a2d,stroke:#7fbf7f,color:#ffffff
    classDef bad fill:#5a1e1e,stroke:#d55b5b,color:#ffffff
```

#### Your part: the worker nodes

EKS protects only the control plane. Suppose all three `MyWebApi` pods run on worker nodes in zone A. When zone A fails, the control plane survives, but your app goes down.

To prevent this, give the cluster subnets in at least two Availability Zones, and run worker nodes in each.

---

### 7. Putting it together: follow one deployment

You now know every part. Here they all work together to start three `MyWebApi` pods.

#### Let's follow what happens when you ask for three pods

1. You run a `kubectl` command on your laptop. kubectl sends "I want three `MyWebApi` pods" to the API server endpoint over HTTPS.
2. The API server checks that you are allowed to do this. It saves the desired state in etcd.
3. The controller manager sees three pods wanted and none existing. It asks the API server to create three pod records.
4. The scheduler sees three pods with no node. It picks a node for each, based on free CPU and memory.
5. The kubelet on each chosen node asks the API server for its pods. It sees a new pod assigned to it.
6. The kubelet tells containerd to pull the `MyWebApi` image and start the container.
7. The kubelet reports "running" to the API server, which saves it in etcd.

```mermaid
sequenceDiagram
    participant You as You (kubectl)
    participant API as API server
    participant DB as etcd
    participant CM as Controller manager
    participant S as Scheduler
    participant K as kubelet on a node
    You->>API: I want 3 MyWebApi pods
    API->>DB: Save desired state
    CM->>API: 3 wanted, 0 exist: create 3 pods
    S->>API: Pod 1 on node A, pods 2 and 3 on B and C
    K->>API: Which pods are mine?
    K->>K: containerd starts the container
    K->>API: Pod is running
    API->>DB: Save current state
```

Steps 1 to 4 happen in the control plane, which AWS runs. Steps 5 to 7 happen in the data plane, on your worker nodes.

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "The data plane and the worker nodes are different things." | They are the same. The data plane is all of the worker nodes together. |
| "If the control plane goes down, my app goes down." | Running pods keep running. Only new starts, changes, and replacements wait. |
| "Each Availability Zone has its own control plane that takes over." | One control plane is spread across three zones, with all instances active at once. |
| "EKS makes my app highly available." | EKS makes the control plane highly available. You must spread your worker nodes across zones. |
| "EKS manages my worker nodes." | Only in Auto Mode or with Fargate. Managed node groups help, and with self-managed nodes you do it all. |
| "EKS is free because Kubernetes is free." | Each cluster costs $0.10 per hour, plus the EC2 instances or Fargate it runs on. |

---

### Test yourself

<details>
<summary>1. Name the three jobs of orchestration, with one example each.</summary>

Placement puts each pod on a node with enough free CPU and memory. Failover starts a replacement when a pod or node dies. Scaling changes the number of pods, by hand or with horizontal pod autoscaling.

</details>

<details>
<summary>2. What is the difference between the control plane and the data plane?</summary>

The control plane stores the desired state and decides what runs where. AWS runs it in an AWS-owned account. The data plane is the worker nodes that run your pods, in your VPC or on Fargate.

</details>

<details>
<summary>3. When would you pick self-managed nodes over Auto Mode?</summary>

When you need full control of the EC2 instance, such as a custom AMI, OS settings, or SSH access. Auto Mode uses Bottlerocket and blocks SSH.

</details>

<details>
<summary>4. Availability Zone A fails. Why does the EKS control plane keep working, and what must you have done for your app to keep working?</summary>

The endpoint sends requests to an API server in another zone. Two of three etcd members still agree, which is a quorum. Your app survives only if your worker nodes also run in another zone.

</details>

You should be able to explain these without looking:

- What EKS runs for you, and what you still run.
- The four parts of the control plane and the three parts of a worker node.
- Why one lost Availability Zone does not stop the EKS control plane.

---

### Practical notes

#### Cost

- The control plane costs $0.10 per cluster per hour, even with no nodes and no pods. That is about $73 a month.
- Standard support for a Kubernetes version lasts 14 months after EKS releases it. After that, the fee rises to $0.60 per hour. Upgrade on time to avoid this.
- Worker nodes are billed on top: EC2 instances, or Fargate per pod. Auto Mode adds a fee for each instance.

#### Limits and trade-offs

- EKS runs the control plane, but you still choose and start each Kubernetes version upgrade.
- Auto Mode gives up SSH access and custom AMIs in exchange for less work.
- Kubernetes has more to learn than ECS. Choose EKS for a reason, such as existing Kubernetes skills or multi-cloud plans.

#### Real-world pitfalls

- A cluster left running after a demo costs about $73 a month before any node starts.
- Worker nodes in one subnet, in one Availability Zone, undo the control plane's high availability.

---

## My notes / practice

- [ ] Draw the control plane and the data plane from memory. Label the four control plane parts and the three worker node parts.
- [ ] Explain, out loud, what happens to running pods when the control plane is unreachable.
- [ ] Open the EKS console, choose **Create cluster**, and read the **Quick configuration (with EKS Auto Mode)** form from section 4. Choose **Cancel** at the end, so nothing is created or billed.
- [ ] Work out the yearly control plane cost of one cluster on standard support, then on extended support.
- [ ] After [Lesson 24](24-install-kubectl-and-eksctl.md) installs eksctl and kubectl, create a small Auto Mode cluster, then delete it.

  **Warning:** This creates a billable EKS cluster ($0.10 per hour) and, once pods run, billable EC2 instances. Delete it the same day.

  First, write a cluster config file. You write it, and eksctl reads it.

  ```yaml
  # File: C:\eks-demo\demo-auto.yaml
  apiVersion: eksctl.io/v1alpha5   # the eksctl config file format
  kind: ClusterConfig              # this file describes one cluster
  metadata:
    name: demo-auto                # the cluster name
    region: us-west-2              # the Region the cluster lives in
  autoModeConfig:
    enabled: true                  # let AWS run the worker nodes (EKS Auto Mode)
  ```

  ```powershell
  # Build the cluster, its VPC, and its IAM roles from the file. It takes about 15 minutes.
  eksctl create cluster -f C:\eks-demo\demo-auto.yaml

  # Ask the API server which worker nodes exist. Auto Mode adds nodes only when pods need them.
  kubectl get nodes
  ```

  Cleanup:

  ```powershell
  # Delete the cluster, its nodes, and the VPC and roles eksctl created
  eksctl delete cluster -f C:\eks-demo\demo-auto.yaml

  # Confirm nothing is left. The list should be empty.
  aws eks list-clusters --region us-west-2
  ```

---

| Previous | Course | Next |
|:---|:---:|---:|
| Lesson 20 (notes not written yet) | [Course index](../README.md) | Lesson 22 (notes not written yet) |
