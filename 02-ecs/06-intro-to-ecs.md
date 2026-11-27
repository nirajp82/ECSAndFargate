# Lesson 6 — Intro to ECS

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 2:** ECS &nbsp;·&nbsp; **Completed:** November 27, 2026

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 5: Intro to Containers](../01-introduction/05-intro-to-containers.md) | [Course index](../README.md) | [Lesson 7: Intro to Fargate →](07-intro-to-fargate.md) |

---

**On this page**

| Section | What it covers |
|:---|:---|
| [Revision summary](#revision-summary) | The whole lesson on one screen |
| [Words to know](#words-to-know) | Every term, in plain words |
| [1. Why containers need an orchestrator](#1-why-containers-need-an-orchestrator) | The problem ECS solves |
| [2. The pieces of ECS on EC2](#2-the-pieces-of-ecs-on-ec2) | Image, registry, cluster, container instances, agent |
| [3. Who does what](#3-who-does-what) | Your jobs versus ECS's jobs, and the three capacity options |
| [4. Scaling the EC2 instances](#4-scaling-the-ec2-instances) | Auto Scaling groups, managed scaling, and the CLI |
| [5. ECS and other AWS services](#5-ecs-and-other-aws-services) | Load balancers, IAM, CloudWatch, Systems Manager |
| [Common mix-ups](#common-mix-ups) | Wrong ideas beginners often have |
| [Test yourself](#test-yourself) | Four quiz questions |
| [Practical notes](#practical-notes) | Cost, security, and real-world pitfalls |
| [My notes / practice](#my-notes--practice) | Hands-on tasks |
| [FAQ](#faq) | Questions and answers |

---

### Revision summary

```mermaid
flowchart LR
    subgraph BEFORE["Earlier lessons"]
        CT["Containers<br/>one package per microservice"]
    end
    subgraph NOW["This lesson"]
        ECS["Amazon ECS on EC2<br/>places, restarts, and scales<br/>containers on your EC2 instances"]
    end
    subgraph NEXT["Next lesson"]
        FG["Fargate<br/>the same, without EC2 instances"]
    end
    CT --> ECS --> FG
    classDef past fill:#3d444d,stroke:#8b949e,color:#ffffff
    classDef now fill:#1f6feb,stroke:#58a6ff,color:#ffffff
    class CT,FG past
    class ECS now
```

**Why it matters:** With many containers on many servers, something must decide where each container runs and restart it when a server fails. ECS does that job.

#### Container orchestration

Running many containers on many servers raises the same questions all day. Which server should a new container run on? What happens to its containers when a server fails? Software that answers these questions for you is a *container orchestrator*. Amazon Elastic Container Service (ECS) is AWS's own orchestrator. It watches the servers and the containers, places each container on a suitable server, and replaces containers that fail.

#### The pieces of ECS on EC2

| Piece | Service | What it does |
|:---|:---|:---|
| Container image | (built by you) | Holds the application code, runtime, libraries, and configuration files. |
| Image registry | Amazon ECR (Elastic Container Registry) | Stores the images. Each server pulls an image from ECR before starting a container. |
| Cluster | Amazon ECS | A named, logical group of capacity for running containers, in one AWS region. |
| Container instance | Amazon EC2 | An EC2 instance registered to the cluster. It runs an operating system, a container runtime such as Docker, and the ECS container agent. |
| ECS container agent | Amazon ECS (runs on each instance) | Connects the instance to ECS, and starts or stops containers when ECS says so. |
| Capacity provider | Amazon ECS | Tells ECS where the capacity comes from. With EC2, it points at an Auto Scaling group of EC2 instances. |

#### Who does what with EC2

The work splits into two layers. ECS runs the containers (*orchestration*). You look after the EC2 servers the containers run on (the *host layer*).

| ECS does: orchestration | You do: the host layer |
|:---|:---|
| Keep the number of containers you asked for running | Choose the instance type, and add or remove instances (or turn on managed scaling so ECS does it) |
| Choose the instance for each container (*placement*) | Patch the operating system |
| Start and stop containers | Update the AMI (the machine image the instances start from) |
| Replace failed containers | Keep Docker, the ECS agent, and the instance network settings working on each instance |

Use the Amazon Linux 2023 ECS-optimized AMI, which comes with the ECS agent and a container runtime installed.

#### Scaling the EC2 instances

1. An Auto Scaling group (an EC2 feature) adds instances when more are needed and removes them when they are not.
2. When you create a cluster with EC2 instances in the console, ECS creates the Auto Scaling group and its launch template for you.
3. With *managed scaling* turned on, ECS decides when the group grows or shrinks. You set only a *target capacity*, a percentage from 1 to 100. The default is 100.
4. ECS publishes a CloudWatch metric named `CapacityProviderReservation`, which equals the instances needed divided by the instances running, times 100.
5. *Managed termination protection* stops scale-in from removing an instance that still runs containers. It works only when managed scaling is on.
6. You can also bring your own Auto Scaling group with custom scaling rules. You must then install and configure the ECS agent yourself.

#### Integration with other AWS services

| Service | What it does for ECS |
|:---|:---|
| Elastic Load Balancing (ELB) | An Application Load Balancer spreads incoming requests across the copies of a service. |
| IAM | A task IAM role gives containers permission to call other AWS services, such as reading from Amazon S3. |
| CloudWatch Logs | Collects the output of every container in one place. |
| AWS Systems Manager | Helps you patch and manage the EC2 instances. |

#### When to use each capacity option

| Choice | Use it when | Example |
|:---|:---|:---|
| EC2 instances | You need control of the servers. | GPU instances, a specific instance type, or software on the host. |
| ECS Managed Instances | You want EC2 instance types, but want AWS to provision, patch, and scale them. | GPU instances without the patching work. |
| Fargate | You do not want to think about servers at all. | Any web API or batch job with no special hardware. |
| ECS-created Auto Scaling group | Almost always, when you use EC2. ECS scales the instances to match the containers. | A normal web service. |
| Your own Auto Scaling group | You need custom scaling rules. | Scaling on a business metric, such as queue length. |

#### Key takeaways

- **A manager asks whether ECS on EC2 means no server work:** No. ECS manages the containers, but your team still patches, updates, and sizes the EC2 instances.
- **The cluster runs out of room during a traffic spike:** Turn on managed scaling for the Auto Scaling group capacity provider. ECS then adds instances when containers cannot be placed.
- **A teammate wants to build a custom Auto Scaling group "for control":** Start with the ECS-created group and managed scaling. Build your own only for a scaling rule ECS cannot express.

---

### Words to know

| Term | Plain meaning |
|:---|:---|
| Container orchestration | Software that decides where containers run, starts and stops them, and replaces them when they fail. |
| Amazon ECS (Elastic Container Service) | AWS's container orchestration service. |
| Amazon ECR (Elastic Container Registry) | AWS's registry, the store where your container images live. |
| Amazon EC2 instance | A virtual server that you rent in AWS. |
| Instance type | The size of an EC2 instance: how many CPUs and how much memory. For example, `t3.medium` has 2 CPUs and 4 GiB of memory. |
| AMI (Amazon Machine Image) | The saved disk image an EC2 instance starts from, including its operating system. |
| ECS-optimized AMI | An AMI from AWS with the ECS container agent and a container runtime already installed. |
| ECS cluster | A named, logical group of capacity in one AWS region where ECS runs your containers. |
| Container instance | An EC2 instance that runs the ECS container agent and is registered to a cluster. |
| ECS container agent | A small program on each container instance that connects it to ECS and starts or stops containers. |
| Container runtime | The software on the server that actually runs containers, such as Docker. |
| Capacity provider | The setting that tells ECS where its servers come from: EC2 instances, ECS Managed Instances, or Fargate. |
| Auto Scaling group | An EC2 feature that keeps a group of instances at the right size, adding and removing instances. |
| Launch template | The recipe an Auto Scaling group uses to start new instances: AMI, instance type, and settings. |
| Scale out / scale in | Add servers / remove servers. |
| Managed scaling | An ECS feature where ECS decides when the Auto Scaling group adds or removes instances. |
| Target capacity | The percentage of instances ECS aims to keep in use. 100 means no spare instances. |
| Managed termination protection | An ECS feature that stops scale-in from removing instances that still run containers. |
| Patching | Installing security and bug fixes on an operating system. |
| Task | ECS's word for one or more containers that run together. A later lesson covers tasks. |

---

### 1. Why containers need an orchestrator

#### The running example

You run the MyWebApi .NET web API from your Docker practice as a real service. Its image, `my-web-api`, is stored in Amazon ECR. You want six copies running at all times. You have an ECS cluster called `demo-cluster` with three `t3.medium` EC2 instances in the `us-east-1` region.

#### The problem

With one laptop and Docker, you start containers yourself. With six copies on three servers, questions pile up:

| Question | Without an orchestrator | With ECS |
|:---|:---|:---|
| Which server runs copy 4? | You pick one and run `docker run` there. | ECS picks a server with enough free CPU and memory. |
| Server B crashes at 2 a.m. | Its two copies are gone until someone notices. | ECS starts two new copies on the other servers. |
| Traffic doubles. | You add servers and start containers by hand. | ECS adds copies, and the Auto Scaling group adds servers. |
| You release version 2. | You stop and start each copy yourself. | ECS replaces the copies in the order you choose. |

An orchestrator works like a restaurant's head waiter. Guests (containers) arrive, and the head waiter seats each group at a table (server) with room. If a table breaks, the head waiter moves the guests.

#### From Docker Compose to ECS

[Docker Compose in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/05_DockerCompose/01_Introduction.md) runs several containers together. ECS does a similar job across many servers.

| | Docker Compose | Amazon ECS |
|:---|:---|:---|
| Runs on | One machine | Many EC2 instances, or Fargate |
| Restarts failed containers | Only with a restart policy, on that one machine | Yes, on any healthy instance |
| Use it when | You develop or test on your own laptop. | You run containers in production on AWS. |

> **Remember this:** One machine, you can manage by hand. Many machines need an orchestrator, and on AWS that is ECS.

---

### 2. The pieces of ECS on EC2

#### Where each piece lives

```mermaid
flowchart LR
    subgraph ACCOUNT["Your AWS account, region us-east-1"]
        ECR["Amazon ECR<br/>image my-web-api"]
        CP["Amazon ECS<br/>(AWS runs this part)"]
        subgraph VPC["Your VPC"]
            subgraph ASG["Auto Scaling group (EC2)"]
                A["Container instance A<br/>OS + Docker + ECS agent<br/>2 copies"]
                B["Container instance B<br/>OS + Docker + ECS agent<br/>2 copies"]
                C["Container instance C<br/>OS + Docker + ECS agent<br/>2 copies"]
            end
        end
    end
    CP -->|"start a copy here"| A
    CP --> B
    CP --> C
    A -->|"pull image"| ECR
    B --> ECR
    C --> ECR
    classDef aws fill:#1f6feb,stroke:#58a6ff,color:#ffffff
    classDef host fill:#1a7f37,stroke:#3fb950,color:#ffffff
    class ECR,CP aws
    class A,B,C host
```

- **ECS itself** is run by AWS in the region. You never log in to it. It is the "brain".
- **The `demo-cluster` cluster** is the name that groups the capacity together.
- **Each container instance** is an EC2 instance in your VPC (your private network in AWS).
- **Amazon ECR** holds the image. Each instance downloads the image before it starts a copy.

#### What runs on each container instance

Each EC2 instance in the cluster needs three things:

1. **An operating system**, such as Amazon Linux 2023.
2. **A container runtime**, such as Docker, which actually runs the containers.
3. **The ECS container agent.** The agent registers the instance with the cluster. It then reports the instance's free CPU and memory, and starts or stops containers when ECS asks.

The Amazon ECS-optimized AMI has all three ready. AWS describes it as "preconfigured with the requirements and recommendations to run your container workloads" ([ECS-optimized AMIs](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs-optimized_AMI.html)).

#### What happens when you ask for six copies

```mermaid
sequenceDiagram
    participant You
    participant ECS as Amazon ECS
    participant Agent as ECS agent on instance A
    participant ECR as Amazon ECR
    You->>ECS: Run 6 copies of my-web-api
    ECS->>ECS: Find instances with free CPU and memory
    ECS->>Agent: Start 2 copies here
    Agent->>ECR: Pull image my-web-api
    Agent->>Agent: Start 2 containers with Docker
    Agent-->>ECS: Both copies are running
    Note over ECS: Instance B and C get 2 copies each in the same way
```

---

### 3. Who does what

#### Shared responsibility with EC2

| Job | Who does it |
|:---|:---|
| Choose the instance type and number of instances | You |
| Patch the operating system | You (AWS Systems Manager can help) |
| Update to a newer AMI | You |
| Watch instance health | You, with ECS help: ECS moves containers off unhealthy instances |
| Scale the number of instances | You, or ECS with managed scaling |
| Decide which instance runs each container | ECS |
| Replace failed containers | ECS |

**Warning:** The Amazon Linux 2 version of the ECS-optimized AMI reached end of life on June 30, 2026. It no longer gets security fixes. Use the Amazon Linux 2023 version for every new cluster.

#### The three capacity options

ECS can get its servers in three ways. A cluster can use more than one.

| | EC2 instances | ECS Managed Instances | Fargate |
|:---|:---|:---|:---|
| Who runs the servers | You | AWS, using EC2 instances | AWS, and you never see servers |
| Who patches the OS | You | AWS, in maintenance windows you set | AWS |
| Instance type choice | Any | Full range of EC2 types | None: you set CPU and memory per task |
| Custom AMI or SSH access | Yes | No | No |
| Use it when | You need full control: GPUs, host software, custom AMIs. | You want EC2 instance types without the patching work. | You want no server work at all. |

ECS Managed Instances runs containers "on the full range of Amazon EC2 instance types while offloading infrastructure management to AWS" ([ECS Managed Instances](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ManagedInstances.html)). This lesson focuses on plain EC2 instances. Fargate is the next lesson.

> **Remember this:** With EC2, ECS manages the containers and you manage the servers.

---

### 4. Scaling the EC2 instances

#### The Auto Scaling group

An Auto Scaling group is an EC2 feature that keeps a group of instances at the right size. It starts new instances from a launch template, which names the AMI and instance type. It removes instances when they are no longer needed.

Think of it as a staffing agency. You say how many workers you need, and the agency sends or recalls people.

#### Option 1: let ECS create and manage the group

You can create a cluster with EC2 instances in the ECS console. Then "Amazon ECS creates an Amazon EC2 launch template and Auto Scaling group on your behalf" ([Auto Scaling group capacity providers](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/asg-capacity-providers.html)). Both names start with `EC2ContainerService-` followed by the cluster name. ECS builds them with an AWS CloudFormation stack.

With *managed scaling* on, ECS decides when the group grows or shrinks:

1. ECS counts how many instances the containers need, including copies still waiting for room.
2. ECS publishes the metric `CapacityProviderReservation` to CloudWatch, in the `AWS/ECS/ManagedScaling` namespace. It equals the instances needed divided by the instances running, times 100.
3. ECS compares the metric with your *target capacity*. The target is a percentage from 1 to 100, and the default is 100.
4. If the metric is above the target, the group adds instances. If it is below, the group removes instances.

For example, the six copies need 4 instances, but 3 are running. The metric is 4 / 3 × 100 ≈ 133. That is above the target of 100, so ECS adds one instance. A target of 80 instead keeps about 20% spare room, so new copies start faster.

*Managed termination protection* stops scale-in from removing an instance that still runs containers. AWS notes that "managed scaling must also be used otherwise managed termination protection doesn't work" ([create-capacity-provider](https://docs.aws.amazon.com/cli/latest/reference/ecs/create-capacity-provider.html)).

#### Option 2: bring your own group

You can build the Auto Scaling group yourself and hand it to ECS. Then you choose the AMI, make sure the ECS agent is installed and points at your cluster, and write your own scaling rules.

| Option | What you do | Use it when |
|:---|:---|:---|
| ECS-created group with managed scaling | Pick the instance type and the minimum and maximum instance count. | Almost always. ECS scales the instances to fit the containers. |
| Your own group | Build the launch template, install the agent, write scaling rules. | You must scale on something ECS does not watch, such as a queue length. |

Either way, the EC2 instances are still yours to patch and update.

#### The same steps with the AWS CLI

The console builds the Auto Scaling group for you. With the CLI, the Auto Scaling group must exist first, and then you connect it to the cluster:

```powershell
# create-cluster: create an empty cluster; --cluster-name: its name (without it, the name is "default")
aws ecs create-cluster --cluster-name demo-cluster

# create-capacity-provider: wrap an existing Auto Scaling group as a capacity provider
# --name: the provider's name (it cannot start with "aws", "ecs", or "fargate")
# autoScalingGroupArn: the full ARN of your Auto Scaling group (placeholder account and ID shown)
# managedScaling: ENABLED lets ECS scale the group; targetCapacity=100 keeps no spare instances
# managedTerminationProtection: ENABLED keeps instances that still run containers during scale-in
#   (the group must also have instance scale-in protection turned on)
aws ecs create-capacity-provider --name demo-asg-cp --auto-scaling-group-provider "autoScalingGroupArn=arn:aws:autoscaling:us-east-1:123456789012:autoScalingGroup:a1b2c3d4-5678-90ab-cdef-EXAMPLE11111:autoScalingGroupName/demo-asg,managedScaling={status=ENABLED,targetCapacity=100},managedTerminationProtection=ENABLED"

# put-cluster-capacity-providers: attach providers to the cluster
# --capacity-providers: the full list (include any the cluster already has)
# --default-capacity-provider-strategy: where new containers go by default; weight=1 for one provider
aws ecs put-cluster-capacity-providers --cluster demo-cluster --capacity-providers demo-asg-cp --default-capacity-provider-strategy capacityProvider=demo-asg-cp,weight=1
```

Creating the Auto Scaling group and launch template is covered in a later lesson.

> **Remember this:** The Auto Scaling group adds and removes servers. With managed scaling, ECS tells it when.

---

### 5. ECS and other AWS services

Running containers on ECS connects them to the rest of AWS with little extra work.

| Service | What it does for the containers | Example with MyWebApi |
|:---|:---|:---|
| Elastic Load Balancing (ELB) | An Application Load Balancer spreads incoming requests across all copies. | Users call one address. The load balancer sends each request to one of the six copies. |
| IAM (Identity and Access Management) | A *task IAM role* gives the containers permission to call AWS services, with no keys stored in the image. | The API reads files from an Amazon S3 bucket. |
| CloudWatch Logs | Collects what each container writes to its console output. | You search all six copies' logs in one place. |
| AWS Systems Manager | Patches and manages the EC2 instances. | You patch all three instances in one run. |
| AWS Cloud Map | Gives services names other services can look up (service discovery). | Another service finds MyWebApi by name instead of IP address. |

Later lessons set up the load balancer, IAM role, and logs in practice.

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "ECS on EC2 means AWS manages my servers." | ECS manages the containers. You patch, update, and size the EC2 instances. |
| "An ECS cluster is a set of servers I must create first." | A cluster is a logical name. It can be empty, and it gets capacity from capacity providers. |
| "Any EC2 instance can run ECS containers." | The instance needs a container runtime and the ECS agent, and must be registered to the cluster. |
| "The Auto Scaling group scales my containers." | The group scales EC2 instances. ECS scales the number of container copies. |
| "A target capacity of 100% is always best." | 100% leaves no spare room, so new copies wait for a new instance to start. A lower target trades cost for speed. |

---

### Test yourself

<details>
<summary>1. One of three EC2 instances in an ECS cluster crashes. What happens to its containers?</summary>

ECS notices that those containers are gone and starts replacements on the other instances that have room. If there is no room and managed scaling is on, the Auto Scaling group adds an instance.
</details>

<details>
<summary>2. Name the three things every EC2 container instance needs.</summary>

An operating system, a container runtime such as Docker, and the ECS container agent. The ECS-optimized AMI includes all three.
</details>

<details>
<summary>3. The CapacityProviderReservation metric is 150 and the target capacity is 100. What does ECS do?</summary>

The metric is above the target, so ECS tells the Auto Scaling group to add instances. A value of 150 means the containers need one and a half times the instances that are running.
</details>

<details>
<summary>4. Your team wants EC2 GPU instances but does not want to patch servers. Which capacity option fits?</summary>

ECS Managed Instances. It runs on the full range of EC2 instance types, and AWS patches and manages the instances.
</details>

---

### Practical notes

#### Cost

- ECS adds no charge of its own when you use EC2 instances. You pay for the instances, their disks, and any load balancer.
- Instances bill while they run, even with no containers on them. Set the Auto Scaling group's minimum to 0 for test clusters.
- CloudWatch Container Insights costs extra. Turn it on only when you need detailed metrics.

#### Security

- Keep the instances on the current Amazon Linux 2023 ECS-optimized AMI, and replace instances regularly to pick up fixes.
- Give each service its own task IAM role with only the permissions it needs.

#### Real-world pitfalls

- Instances too small to fit even one container leave copies waiting forever. Check each container's CPU and memory against the instance type.
- `put-cluster-capacity-providers` replaces the cluster's whole provider list. Include the existing providers, or they are removed.
- Deleting a cluster fails while container instances are still registered to it.

---

## My notes / practice

These tasks use only free calls: an empty cluster runs no EC2 instances. They need the AWS CLI configured for your account.

- [ ] **Find the current ECS-optimized AMI.** Ask AWS Systems Manager for the recommended Amazon Linux 2023 AMI ID:

  ```powershell
  # ssm get-parameters: read a public parameter that AWS keeps up to date
  # --names: the parameter path for the recommended Amazon Linux 2023 ECS-optimized AMI ID
  # --region: the AMI ID is different in each region
  # --query: print only the value (the AMI ID), not the whole response
  aws ssm get-parameters --names /aws/service/ecs/optimized-ami/amazon-linux-2023/recommended/image_id --region us-east-1 --query "Parameters[0].Value"
  ```

  The output is an AMI ID such as `"ami-0abcdef1234567890"`.
- [ ] **Create an empty cluster and look at it.**

  ```powershell
  # create-cluster: create a cluster with no capacity yet (free)
  aws ecs create-cluster --cluster-name demo-cluster --region us-east-1
  # list-clusters: show the ARNs of all clusters in the region
  aws ecs list-clusters --region us-east-1
  # describe-clusters: show details; registeredContainerInstancesCount is 0 because no EC2 instances joined
  aws ecs describe-clusters --clusters demo-cluster --region us-east-1
  ```

- [ ] **Look at the console.** Open the ECS console, choose **Clusters**, then `demo-cluster`. Note the empty **Infrastructure** tab. Do not add EC2 capacity here.

  **Warning:** Choosing "Amazon EC2 instances" when creating a cluster in the console starts EC2 instances. They bill by the second until you delete the cluster and its Auto Scaling group.
- [ ] **Clean up.** Delete the cluster:

  ```powershell
  # delete-cluster: delete the empty cluster
  aws ecs delete-cluster --cluster demo-cluster --region us-east-1
  ```

  If you created a cluster with EC2 instances in the console, delete it from the console instead. That also deletes the CloudFormation stack, the Auto Scaling group, and its instances. Then check the EC2 console's **Instances** page shows none running.

---

## FAQ

**Q1. What does "container orchestration" mean?**
Container orchestration is software that decides which server runs each container, starts and stops containers, and replaces them when they fail. Amazon ECS is AWS's container orchestrator.

**Q2. What is an "ECS cluster"?**
An ECS cluster is a named, logical group of capacity in one AWS region where ECS runs your containers. A cluster can be empty and gets its servers from capacity providers.

**Q3. What is a "container instance" in ECS?**
A container instance is an EC2 instance that runs the ECS container agent and is registered to a cluster. ECS can place containers on it.

**Q4. What does the ECS container agent do?**
The ECS container agent runs on each container instance. It registers the instance with the cluster, reports free CPU and memory, and starts or stops containers when ECS asks.

**Q5. What is a "capacity provider"?**
A capacity provider tells ECS where a cluster's servers come from. The options are an Auto Scaling group of EC2 instances, ECS Managed Instances, or Fargate.

**Q6. With ECS on EC2, who patches the operating system on the servers?**
You do. ECS manages the containers, but patching, AMI updates, and choosing instance types stay with your team.

**Q7. What is "managed scaling" in ECS?**
Managed scaling lets ECS decide when the Auto Scaling group adds or removes EC2 instances. ECS compares its `CapacityProviderReservation` metric with your target capacity, which defaults to 100%.

**Q8. When should I build my own Auto Scaling group instead of letting ECS create one?**
Build your own only when you must scale on something ECS does not watch, such as a queue length. You then also install the ECS agent and write the scaling rules yourself.

**Q9. (Real world) A manager says, "We use ECS now, so nobody needs to look after servers." How do you answer?**
That is true only with Fargate or ECS Managed Instances. With plain EC2 instances, the team still patches the operating system, updates the AMI, and sizes the instances.

**Q10. (Real world) During a sale, new copies of your service stay in "pending" because the cluster is full. What do you change?**
Turn on managed scaling for the Auto Scaling group capacity provider, so ECS adds instances when copies cannot be placed. Lower the target capacity, such as to 80%, to keep spare room for sudden spikes.

**Q11. (Real world) A teammate wants to hand-build the Auto Scaling group "to have more control." How do you answer?**
Start with the ECS-created group and managed scaling, which already scales instances to fit the containers. Build your own only for a scaling rule ECS cannot express, because you then own the agent setup and the rules.

---

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 5: Intro to Containers](../01-introduction/05-intro-to-containers.md) | [Course index](../README.md) | [Lesson 7: Intro to Fargate →](07-intro-to-fargate.md) |
