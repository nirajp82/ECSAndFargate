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
| [1. What Kubernetes orchestration does](#1-what-kubernetes-orchestration-does) | Placement, failover, and scaling |
| [2. The control plane and the worker nodes](#2-the-control-plane-and-the-worker-nodes) | The brain, the hands, and how a request flows between them |
| [3. What AWS manages in EKS](#3-what-aws-manages-in-eks) | Why a company pays for EKS when Kubernetes is free |
| [4. Who runs the worker nodes](#4-who-runs-the-worker-nodes) | Self-managed nodes, managed node groups, Auto Mode, and Fargate |
| [5. High availability across Availability Zones](#5-high-availability-across-availability-zones) | How the control plane survives a lost zone, and your part |
| [Common mix-ups](#common-mix-ups) | Wrong ideas beginners often have |
| [Test yourself](#test-yourself) | Four quiz questions |
| [Practical notes](#practical-notes) | Cost, limits, and pitfalls |
| [My notes / practice](#my-notes--practice) | Hands-on tasks and cleanup |

---

### Revision summary

**Why it matters:** Kubernetes keeps your containers running, but it needs a "brain" that decides what runs where (the *control plane*). Keeping that brain online, patched, and backed up all day is hard, full-time work. Amazon EKS does that work for you, so your team looks after only your apps and the EC2 instances that run them.

#### What orchestration does

| Job | What Kubernetes does |
|:---|:---|
| Placement | Picks a worker node with enough free CPU and memory for each pod. |
| Failover | Starts a replacement pod when a pod or a whole node dies. |
| Scaling | Adds or removes pods to match the count you ask for. With horizontal pod autoscaling, it follows the load. |

You describe the *desired state*, such as "three copies of the web app". Kubernetes compares it with what is running and fixes any gap, again and again.

#### Control plane versus worker nodes

| | Control plane | Worker nodes |
|:---|:---|:---|
| Job | Stores the cluster state and makes every decision | Run your containers |
| Parts | API server, etcd, scheduler, controller manager | kubelet, container runtime, kube-proxy |
| In EKS | Run by AWS, in an AWS-owned account | EC2 instances in your VPC (or Fargate) |

If the control plane is unreachable, pods already running keep running. Nothing new is started, and failed pods are not replaced, until it is back.

#### What AWS manages in EKS

- AWS runs the control plane: the API server instances, the etcd database, patching, scaling, and replacing failed instances.
- You still own your applications, the VPC, cluster settings, and (except in Auto Mode or Fargate) the worker nodes.
- Each cluster gets its own control plane. It costs $0.10 per cluster per hour (about $73 a month) while its Kubernetes version has standard support, and $0.60 per hour on extended support.

#### When to use each node option

| Choice | Use it when | Example |
|:---|:---|:---|
| Self-managed nodes | You need full control of the EC2 instance, its AMI, and its OS | A custom hardened image your security team requires |
| Managed node groups | You want EC2 control, but AWS should handle updating the nodes | A team that tunes instance types but does not want to drain nodes by hand |
| Auto Mode | You want AWS to pick, launch, patch, and scale nodes for you | A small team that only wants to deploy apps |
| Fargate | Each pod should run on its own AWS-run compute, with no nodes at all | Small, bursty web services that need no GPUs |

#### High availability

- The EKS control plane has at least two API server instances and three etcd instances, spread across three Availability Zones in one Region.
- All of them work at once. There is no standby that "takes over".
- etcd keeps working while a majority (two of three) of its members agree. AWS replaces a failed instance, in another zone if needed.
- Your worker nodes are your job: put them in subnets in at least two Availability Zones, so your pods can spread across zones too.

#### Key takeaways

- **A manager asks why the company should pay for EKS when Kubernetes is free.** The fee buys a highly available, patched control plane across three zones. Running that yourself needs people, monitoring, and on-call time that cost far more than $73 a month.
- **A teammate says an Availability Zone outage will take the cluster down.** The control plane spans three zones and keeps working with one lost. Your apps survive only if your worker nodes are also spread across zones.
- **A new team with no Kubernetes experience asks which node option to use.** Start with Auto Mode, so AWS launches, patches, and scales the nodes. Move to managed node groups or self-managed nodes only when you need control Auto Mode does not give.

---

### Words to know

| Term | Plain meaning |
|:---|:---|
| Kubernetes | Free, open-source software that runs and manages containers across many computers. |
| Orchestration | Deciding where containers run, restarting them when they fail, and changing how many run. |
| Cluster | One Kubernetes setup: a control plane plus the worker nodes it manages. |
| Pod | The smallest thing Kubernetes runs: one or more containers that start and stop together. Lesson 26 covers pods. |
| Desired state | What you asked for, such as "three pods of the web app". |
| Horizontal pod autoscaling | Kubernetes adding or removing pods by itself, based on how busy they are. |
| Control plane | The part of Kubernetes that stores the cluster state and makes decisions. It runs no app containers. |
| Worker node | A computer, usually an EC2 instance, that runs your pods. Also called the *data plane*. |
| API server | The control plane's front door. Every request, from you or from a node, goes through it. |
| etcd | The control plane's database. It holds the desired state and the current state of the cluster. |
| Scheduler | The control plane part that picks a worker node for each new pod. |
| Controller manager | The control plane part that keeps comparing desired state with real state, and fixes gaps. |
| kubelet | An agent on each worker node. It asks the API server what to run, and starts the containers. |
| kube-proxy | A program on each worker node that sets up network rules so pods can reach each other. |
| kubectl | The command-line tool you use to talk to the API server. Lesson 24 installs it. |
| Amazon EKS | Amazon Elastic Kubernetes Service. An AWS service that runs the Kubernetes control plane for you. |
| Availability Zone (AZ) | One or more separate data centers inside an AWS Region, with their own power and network. |
| Quorum | A majority of etcd members (two of three). etcd accepts changes only while a quorum agrees. |
| Self-managed nodes | Worker nodes on EC2 instances that you launch, patch, and scale yourself. |
| Managed node group | EC2 worker nodes in your account that EKS creates and updates for you. |
| EKS Auto Mode | An EKS setting where AWS picks, launches, patches, scales, and replaces the worker nodes. |
| Bottlerocket | A small, locked-down Linux made by AWS for running containers. Auto Mode nodes use it. |

---

### 1. What Kubernetes orchestration does

Imagine you run an online shop. The web app runs in a container, and you want three copies of it on three EC2 instances. Customers should never notice when one copy dies. On busy days, you want more copies.

Doing this by hand means three jobs:

- Choosing an EC2 instance with room for each copy.
- Noticing a dead copy at 3 a.m. and starting a new one.
- Adding copies on busy days, and removing them afterwards.

A *container orchestrator* does these three jobs for you. Kubernetes is the most widely used one. If you know ECS, you already know the idea: the ECS service scheduler does the same jobs for tasks ([Lesson 15](../02-ecs/15-ecs-tasks-and-services.md)).

#### Placement

Placement's job is to put each pod on a worker node that can hold it. You say a pod needs 0.5 vCPU and 512 MiB of memory. The scheduler skips nodes without that much free room, and picks one that has it.

#### Failover

Failover's job is to replace what dies. Suppose node 2 crashes and takes one web pod with it. Kubernetes sees only two pods running against a desired three. It starts a third pod on node 1 or node 3.

#### Scaling

Scaling's job is to change the number of pods. You change "three" to "six" with one command, and three more pods start. Kubernetes can also change the count for you. It watches how busy the pods are, such as their CPU use, and adds or removes pods. This is called *horizontal pod autoscaling* (a later lesson).

**Important:** All three jobs come from one loop. Kubernetes compares the desired state with the real state, and acts on any difference. It never stops checking.

```mermaid
flowchart TD
    want["Desired state in etcd<br/>3 web pods"] --> compare{"How many pods<br/>are running?"}
    compare -- "Fewer than 3<br/>(a pod or node died)" --> start["Start new pods<br/>on healthy nodes"]
    compare -- "More than 3<br/>(you scaled down)" --> stop["Stop the extra pods"]
    compare -- "Exactly 3" --> wait["Do nothing"]
    start --> compare
    stop --> compare
    wait --> compare
    style want fill:#1e3a5f,stroke:#5b9bd5,color:#ffffff
    style start fill:#2d4a2d,stroke:#7fbf7f,color:#ffffff
    style stop fill:#5a3a1e,stroke:#d5a05b,color:#ffffff
```

#### ECS and EKS side by side

| | Amazon ECS | Amazon EKS |
|:---|:---|:---|
| Orchestrator | AWS's own design | Kubernetes, the open-source standard |
| What you run | Tasks, from a task definition | Pods, from a Kubernetes manifest (a YAML file) |
| Control plane cost | Free | $0.10 per cluster per hour |
| Use it when | You only run on AWS and want the simplest setup | You already use Kubernetes, or need to run the same setup on other clouds or on-premises |

---

### 2. The control plane and the worker nodes

Beginners often mix these up, because both are "part of the cluster". The control plane decides. The worker nodes do the work.

Think of a restaurant. The manager takes orders, decides which cook makes each dish, and notices when a cook goes home sick. The cooks make the food. The manager never cooks.

#### The control plane

The control plane's job is to store what you want and make it happen. It has four main parts:

| Part | Its job |
|:---|:---|
| API server | Receives every request and checks who is allowed to make it |
| etcd | Stores the desired state and the current state |
| Scheduler | Picks a node for each new pod |
| Controller manager | Watches for gaps between desired and real state, and asks for fixes |

**Important:** The control plane does real work: it decides and records. What it does not do is run your app containers.

#### The worker nodes

A worker node's job is to run pods. Each node has three parts:

| Part | Its job |
|:---|:---|
| kubelet | Asks the API server which pods belong on this node, starts them, and reports their health |
| Container runtime (containerd) | Actually starts and stops the containers |
| kube-proxy | Sets up network rules so traffic reaches the right pod |

The kubelet plays the same role as the ECS container agent on an ECS container instance.

#### How the parts are layered

```mermaid
flowchart LR
    you["You<br/>kubectl"]
    subgraph cp["Control plane: decides"]
        api["API server"]
        etcd[("etcd<br/>cluster state")]
        sch["Scheduler"]
        cm["Controller manager"]
        sch --> api
        cm --> api
        api --> etcd
    end
    subgraph node1["Worker node 1: runs pods"]
        k1["kubelet"] --> rt1["Container runtime"] --> p1["Web pod"]
        kp1["kube-proxy"]
    end
    subgraph node2["Worker node 2: runs pods"]
        k2["kubelet"] --> rt2["Container runtime"] --> p2["Web pod"]
        kp2["kube-proxy"]
    end
    you --> api
    k1 --> api
    k2 --> api
    style cp fill:#1e3a5f,stroke:#5b9bd5,color:#ffffff
    style node1 fill:#2d4a2d,stroke:#7fbf7f,color:#ffffff
    style node2 fill:#2d4a2d,stroke:#7fbf7f,color:#ffffff
```

Every arrow points at the API server. The scheduler, the controller manager, and each kubelet never talk to each other directly. They all read and write through the API server, and only the API server touches etcd.

#### Let's follow what happens when you ask for three web pods

1. You run a `kubectl` command on your laptop. kubectl sends "I want three web pods" to the API server over HTTPS.
2. The API server checks that you are allowed to do this. Then it saves the desired state in etcd.
3. The controller manager sees three pods wanted and zero existing. It asks the API server to create three pod records.
4. The scheduler sees three pods with no node. It picks a node for each, based on free CPU and memory, and records the choice.
5. The kubelet on each chosen node asks the API server for its pods. It sees a new pod assigned to it.
6. The kubelet tells the container runtime to pull the image and start the container.
7. The kubelet reports "running" back to the API server, which saves it in etcd.

```mermaid
sequenceDiagram
    participant You as You (kubectl)
    participant API as API server
    participant DB as etcd
    participant CM as Controller manager
    participant S as Scheduler
    participant K as kubelet on a node
    You->>API: I want 3 web pods
    API->>DB: Save desired state
    CM->>API: 3 wanted, 0 exist: create 3 pods
    S->>API: Put pod 1 on node A, pods 2 and 3 on B and C
    K->>API: Which pods are mine?
    K->>K: Container runtime starts the container
    K->>API: Pod is running
    API->>DB: Save current state
```

#### Why keep them apart

- **The control plane stays fast.** Busy apps on the nodes never slow down its decisions.
- **A node can fail safely.** The control plane notices and moves the pods elsewhere.
- **The control plane can fail without stopping your app.** Running pods keep running, because each kubelet keeps its containers alive. You just cannot start, change, or replace anything until it returns.

---

### 3. What AWS manages in EKS

Kubernetes is free to download. So why would a company pay for EKS? Because running the control plane well is hard, constant work.

Think of owning an office building versus renting an office. Owning means no rent, but you pay for repairs, security, and cleaning yourself.

#### What a self-managed control plane needs

If you run Kubernetes yourself on EC2 instances, your team must:

- Run at least three etcd members across Availability Zones, and back them up.
- Run several API server instances behind a load balancer.
- Patch and upgrade every control plane part, in the right order, with no downtime.
- Watch it day and night, and fix it when an instance fails.

#### Who manages what

| Piece | Self-managed Kubernetes | Amazon EKS |
|:---|:---|:---|
| API server and etcd | You | AWS |
| Control plane patching and scaling | You | AWS |
| Replacing failed control plane instances | You | AWS |
| Kubernetes version upgrades | You | You choose when; AWS performs the control plane upgrade |
| Worker nodes | You | Depends on the node option (section 4) |
| VPC, subnets, security groups | You | You |
| Your apps, their security, and monitoring | You | You |
| Use it when | You need full control, or must run where EKS is not available | You want Kubernetes without running its control plane |

```mermaid
flowchart LR
    subgraph self["Self-managed Kubernetes"]
        direction TB
        a1["Your apps"]:::you --> a2["Worker nodes"]:::you --> a3["Control plane:<br/>API server, etcd"]:::you --> a4["EC2 instances, VPC"]:::you
    end
    subgraph eks["Amazon EKS"]
        direction TB
        b1["Your apps"]:::you --> b2["Worker nodes<br/>(you, or AWS in Auto Mode)"]:::mixed --> b3["Control plane:<br/>API server, etcd"]:::aws --> b4["VPC"]:::you
    end
    classDef you fill:#2d4a2d,stroke:#7fbf7f,color:#ffffff
    classDef aws fill:#1e3a5f,stroke:#5b9bd5,color:#ffffff
    classDef mixed fill:#5a3a1e,stroke:#d5a05b,color:#ffffff
```

Green is your work, blue is AWS's work, and orange depends on the node option you choose (section 4).

Each EKS cluster gets its own control plane. It is not shared with other clusters or AWS accounts. It runs in an AWS-owned account and VPC. Your worker nodes reach it through the cluster's *API server endpoint*, a URL that EKS gives each cluster. EKS also places elastic network interfaces (ENIs) in subnets you choose, so the control plane can reach the kubelets on your nodes.

#### What a running cluster shows

After EKS creates the cluster, its page in the EKS console (EKS, **Clusters**, then the cluster name) shows what AWS now runs for you. Account details are blacked out below.

![EKS console overview of a new Auto Mode cluster: status Active, Kubernetes version 1.34, standard support period, API server endpoint, cluster IAM role, EKS Auto Mode enabled, and control plane scaling tier Standard](../images/21-eks-cluster-overview.png)

| Field | What it means |
|:---|:---|
| Status: Active | The control plane is running and accepts requests. The $0.10 hourly fee runs from now. |
| Support period | The date standard support for this Kubernetes version ends. After it, the fee rises to $0.60 per hour unless you upgrade. |
| API server endpoint | The URL that kubectl and your nodes send every request to. |
| Cluster IAM role ARN | The IAM role the control plane uses to act in your account. |
| EKS Auto Mode: Enabled | AWS runs the worker nodes. The Node IAM role next to it is what each node uses. |
| Control plane scaling tier: Standard | EKS scales the control plane up as needed. Paid *provisioned* tiers keep a larger minimum size for very busy clusters. |

You can see the same details from the AWS CLI:

```powershell
# Ask EKS for the cluster's status, version, and API server endpoint
#   --name      the cluster name
#   --region    the Region the cluster lives in
#   --query     keep only these fields from the long JSON answer
aws eks describe-cluster --name demo-auto --region us-west-2 --query "cluster.{status:status,version:version,endpoint:endpoint}"
```

#### Why this division pays off

- Your team spends its time on apps, not on etcd backups and upgrades.
- AWS spreads the cost of skilled operators across many customers.
- The control plane fee is $0.10 per hour, about $73 a month. One engineer's on-call hours cost far more.

---

### 4. Who runs the worker nodes

EKS always runs the control plane. The worker nodes are a separate choice, with four options. They differ in how much of the node AWS looks after.

Think of renting a flat. You can maintain it yourself, pay a building manager to maintain it, or stay in a serviced apartment where you just bring your bags.

#### Self-managed nodes

With self-managed nodes, you do everything. You create an EC2 Auto Scaling group, choose the AMI, and join the instances to the cluster. You patch the OS, replace old AMIs, and move pods off a node before you stop it (this is called *draining*). You can connect to the instance with SSH.

#### Managed node groups

With a managed node group, EKS does the routine node work, but you still make the choices. You pick the instance types and the minimum, maximum, and desired number of nodes. EKS creates the EC2 instances in an Auto Scaling group in your account. When you start an update, EKS drains each old node and replaces it with a patched one.

**Important:** A managed node group does not add nodes just because pods are waiting for room. For that, you install a node autoscaler such as Cluster Autoscaler or Karpenter.

#### EKS Auto Mode

With Auto Mode, AWS does the node work. AWS:

- Picks an instance type and launches an EC2 instance when pods need room. It removes the instance when it is empty.
- Runs each node on Bottlerocket, with a read-only root file system.
- Patches nodes by replacing them. A node lives at most 21 days, and you can lower that.
- Also manages pod networking, cluster DNS, load balancers, and block storage, which you would otherwise install as add-ons.

The nodes are still EC2 instances in your account, but you cannot connect to them with SSH or Session Manager.

**Important:** In Auto Mode you pay for the EC2 instances plus an Auto Mode fee for each instance. It is not free on top of EC2.

#### What the console asks for

When you create a cluster in the EKS console (EKS, **Clusters**, **Create cluster**), **Quick configuration (with EKS Auto Mode)** is the default. It asks for only six things.

![EKS console Configure cluster page with Quick configuration (with EKS Auto Mode) selected, showing the Name, Kubernetes version, Cluster IAM role, Node IAM role, VPC, and Subnets fields](../images/21-eks-create-cluster-auto-mode.png)

| Field | What it means |
|:---|:---|
| Name | The cluster's name. You cannot change it later. |
| Kubernetes version | The version the control plane runs. Pick the newest one offered, so standard support lasts longest. |
| Cluster IAM role | An IAM role the control plane uses to manage AWS resources in your account, such as EC2 instances and load balancers. You cannot change it later. |
| Node IAM role | An IAM role each node's EC2 instance uses to join the cluster and pull images. |
| VPC | Your VPC, where the nodes run. |
| Subnets | Where the control plane places its ENIs, and where nodes can run. Pick subnets in at least two Availability Zones. |

**Custom configuration** shows every setting, and lets you turn Auto Mode off and add node groups later.

#### Comparing the four options

| Option | Who looks after the nodes | Can you SSH in? | Use it when |
|:---|:---|:---:|:---|
| Self-managed nodes | You, completely | Yes | You need a custom AMI or OS settings no other option allows |
| Managed node groups | EKS creates and updates them; you start each update | Yes | You want to choose instance types, but not drain and patch by hand |
| Auto Mode | AWS, completely | No | You want to focus on apps and let AWS run the nodes |
| Fargate | AWS; there is no node you can see | No | Each pod should get its own isolated compute, and you need no GPUs or agents on every node |

#### Choosing an option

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

This mirrors ECS: self-managed nodes are like ECS on EC2 container instances, and EKS on Fargate is like ECS on Fargate ([Lesson 7](../02-ecs/07-intro-to-fargate.md)).

---

### 5. High availability across Availability Zones

High availability means the cluster keeps working when part of AWS fails. EKS designs the control plane for this from the start. You do not turn anything on.

Think of a three-person committee. Any two members can still vote and decide. Losing one member does not stop the committee.

#### How the control plane is spread

EKS runs at least two API server instances and three etcd instances. They sit in three Availability Zones within one Region. All of them are active at the same time.

**Important:** This is one control plane spread across three zones. It is not three separate control planes waiting to take over from each other.

#### How the parts know one has failed

- **API servers:** The cluster's API server endpoint sends each request only to a healthy API server instance. Your kubectl and your nodes always use the same endpoint URL.
- **etcd:** The three etcd members constantly send each other small "I am alive" messages (heartbeats). One member is the leader. If the leader stops answering, the other two elect a new one. Changes are saved only when a majority agrees.
- **AWS:** EKS watches every control plane instance. It replaces a failed one, in a different Availability Zone if needed.

#### Let's follow what happens when one Availability Zone fails

1. Zone A goes down. One API server instance and one etcd member go with it.
2. The API server endpoint stops sending requests to the lost API server. The one in another zone answers them.
3. Two of three etcd members still run. That is a majority, so etcd keeps saving changes.
4. EKS launches replacement instances, in a healthy zone if needed.
5. Your kubectl commands kept working throughout, and so did the API server endpoint.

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

EKS protects only the control plane. If all your worker nodes sit in zone A, your app still goes down with zone A. Give the cluster subnets in at least two Availability Zones, and run nodes in each.

#### Putting it together

```mermaid
flowchart LR
    you["You<br/>kubectl"]
    subgraph aws["AWS-owned account and VPC: EKS control plane"]
        ep["API server endpoint"]
        subgraph az1["AZ a"]
            api1["API server"]
            e1["etcd"]
        end
        subgraph az2["AZ b"]
            api2["API server"]
            e2["etcd"]
        end
        subgraph az3["AZ c"]
            e3["etcd"]
        end
    end
    subgraph vpc["Your account: your VPC"]
        subgraph s1["Subnet in AZ a"]
            n1["Worker node<br/>EC2 instance + kubelet"]
        end
        subgraph s2["Subnet in AZ b"]
            n2["Worker node<br/>EC2 instance + kubelet"]
        end
    end
    you --> ep
    ep --> api1
    ep --> api2
    n1 --> ep
    n2 --> ep
    style aws fill:#1e3a5f,stroke:#5b9bd5,color:#ffffff
    style vpc fill:#2d4a2d,stroke:#7fbf7f,color:#ffffff
```

AWS runs and pays for everything in the blue box, behind the $0.10 hourly fee. Everything in the green box is in your account, and spreading it across zones is your job.

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "The control plane does no work." | It does all the deciding and record keeping. It just runs none of your app containers. |
| "If the control plane goes down, my app goes down." | Running pods keep running. Only new starts, changes, and replacements wait. |
| "Each Availability Zone has its own control plane that takes over." | There is one control plane spread across three zones, with all instances active at once. |
| "EKS makes my app highly available." | EKS makes the control plane highly available. You must spread your worker nodes across zones. |
| "EKS manages my worker nodes." | Only in Auto Mode or with Fargate. With managed node groups it helps; with self-managed nodes you do it all. |
| "EKS is free because Kubernetes is free." | Each cluster costs $0.10 per hour, plus the EC2 instances or Fargate it runs on. |

---

### Test yourself

<details>
<summary>1. A worker node crashes and takes two pods with it. Which part of Kubernetes notices, and what happens?</summary>

The controller manager sees fewer pods than the desired count. It asks for new pods, the scheduler places them on healthy nodes, and those nodes' kubelets start them.

</details>

<details>
<summary>2. In an EKS cluster, which parts does AWS run, and which do you run with self-managed nodes?</summary>

AWS runs the control plane: the API servers, etcd, their patching, scaling, and replacement. You run the worker nodes, the VPC, and your apps.

</details>

<details>
<summary>3. Availability Zone A fails. Why does the EKS control plane keep working?</summary>

The API server endpoint sends requests to the API server in another zone. Two of the three etcd members still run, which is a majority, so etcd keeps saving changes. EKS then replaces the lost instances.

</details>

<details>
<summary>4. When would you pick self-managed nodes over Auto Mode?</summary>

When you need full control of the EC2 instance, such as a custom AMI, OS settings, or SSH access. Auto Mode uses Bottlerocket and blocks SSH.

</details>

You should be able to explain these without looking:

- The three jobs of orchestration, with one example each.
- The four parts of the control plane and the three parts of a worker node.
- Why one lost Availability Zone does not stop the EKS control plane.

---

### Practical notes

#### Cost

- The control plane costs $0.10 per cluster per hour, even with no nodes and no pods. That is about $73 a month.
- When a Kubernetes version leaves standard support (14 months after release), the fee rises to $0.60 per hour. Upgrade on time to avoid this.
- Worker nodes are billed on top: EC2 instances, or Fargate per pod. Auto Mode adds a fee for each instance.

#### Limits and trade-offs

- EKS runs the control plane, but you still choose and start each Kubernetes version upgrade.
- Auto Mode gives up SSH access and custom AMIs in exchange for less work.
- Kubernetes has more to learn than ECS. Choose EKS for a reason, such as existing Kubernetes skills or multi-cloud plans.

#### Real-world pitfalls

- A cluster left running for a forgotten demo costs about $73 a month before any node starts.
- Nodes in one subnet, in one Availability Zone, undo the control plane's high availability.

---

## My notes / practice

- [ ] Draw the control plane and the worker nodes from memory. Label the four control plane parts and the three node parts.
- [ ] Explain, out loud, what happens to running pods when the control plane is unreachable.
- [ ] Open the EKS console, choose **Create cluster**, and read the **Quick configuration (with EKS Auto Mode)** form shown in section 4. Choose **Cancel** at the end, so nothing is created or billed.
- [ ] Work out the yearly control plane cost of one cluster on standard support, then on extended support.
- [ ] After lesson 24 installs eksctl and kubectl, create a small Auto Mode cluster, then delete it.

  **Warning:** This creates a billable EKS cluster ($0.10 per hour) and, once pods run, billable EC2 instances. Delete it the same day.

  ```powershell
  # eksctl builds the cluster, its VPC, and its IAM roles. It takes about 15 minutes.
  #   --name demo-auto      the cluster name
  #   --region us-west-2    the Region the cluster lives in
  #   --enable-auto-mode    let AWS run the worker nodes (EKS Auto Mode)
  eksctl create cluster --name demo-auto --region us-west-2 --enable-auto-mode

  # Ask the API server which worker nodes exist. Auto Mode adds nodes only when pods need them.
  kubectl get nodes
  ```

  Cleanup:

  ```powershell
  # Delete the cluster, its nodes, and the VPC and roles eksctl created
  eksctl delete cluster --name demo-auto --region us-west-2

  # Confirm nothing is left. The list should be empty.
  aws eks list-clusters --region us-west-2
  ```

---

| Previous | Course | Next |
|:---|:---:|---:|
| Lesson 20 (notes not written yet) | [Course index](../README.md) | Lesson 22 (notes not written yet) |
