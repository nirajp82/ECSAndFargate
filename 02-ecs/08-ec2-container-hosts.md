# Lesson 8 — EC2 Container Hosts

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 2:** ECS &nbsp;·&nbsp; **Completed:** November 27, 2026

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 7: Intro to Fargate](07-intro-to-fargate.md) | [Course index](../README.md) | Lesson 9 (notes not written yet) |

---

**On this page**

| Section | What it covers |
|:---|:---|
| [Revision summary](#revision-summary) | The whole lesson on one screen |
| [Words to know](#words-to-know) | Every term, in plain words |
| [1. Amazon ECR: where the images live](#1-amazon-ecr-where-the-images-live) | What a registry does, tags, encryption, access, and pushing an image |
| [2. From one app per server to a container host](#2-from-one-app-per-server-to-a-container-host) | Traditional EC2 versus a container host, and what containers share |
| [3. A cluster of container hosts](#3-a-cluster-of-container-hosts) | How ECS picks a host, and what happens when a host fails |
| [4. The ECS agent](#4-the-ecs-agent) | The bridge between ECS and each instance, and how an instance joins a cluster |
| [5. Looking after the hosts](#5-looking-after-the-hosts) | Patching, the agent, scaling, and the Fargate alternative |
| [Common mix-ups](#common-mix-ups) | Wrong ideas beginners often have |
| [Test yourself](#test-yourself) | Four quiz questions |
| [Practical notes](#practical-notes) | Cost, security, and pitfalls |
| [My notes / practice](#my-notes--practice) | Hands-on tasks |
| [FAQ](#faq) | Questions and answers |

---

### Revision summary

```mermaid
flowchart LR
    subgraph ECRBOX["Amazon ECR: stores the images"]
        IMG["Image my-web-api<br/>tags 1.0 and 1.1"]
    end
    subgraph ECSBOX["Amazon ECS: the orchestrator"]
        CP["ECS decides which host<br/>runs each container"]
    end
    subgraph CLUSTER["Your VPC: a cluster of EC2 container hosts"]
        direction TB
        H1["EC2 host 1<br/>OS + Docker + ECS agent<br/>containers"]
        H2["EC2 host 2<br/>OS + Docker + ECS agent<br/>containers"]
    end
    CP <-->|"the ECS agent on each host<br/>talks to ECS"| CLUSTER
    CLUSTER -->|"each host pulls images"| ECRBOX
    classDef aws fill:#1f6feb,stroke:#58a6ff,color:#ffffff
    classDef host fill:#9a6700,stroke:#d29922,color:#ffffff
    class IMG,CP aws
    class H1,H2 host
```

**Why it matters:** ECS can only use an EC2 instance that runs the ECS agent. You must still patch, update, and scale those instances yourself.

#### Amazon ECR

Amazon ECR (Elastic Container Registry) is AWS's private store for container images.

| Feature | What it does |
|:---|:---|
| Repositories | One repository per app, such as `my-web-api`, in one account and region. |
| Tags | Each version of an image gets a label, such as `1.0` or `1.1`. Tag immutability stops anyone from reusing a tag. |
| Encryption | Images are always encrypted at rest. The default key is managed by AWS (AES-256). You can choose an AWS KMS key instead. |
| Access control | IAM policies decide who can push and pull. |
| Lifecycle policies | Rules that delete old images automatically, such as "keep the last 10". |

To push, you log Docker in with `aws ecr get-login-password`, tag the image with the repository address, and run `docker push`.

#### Traditional EC2 versus an EC2 container host

| | Traditional EC2 | EC2 container host |
|:---|:---|:---|
| What runs on one instance | One app, installed straight on the operating system | Many containers, each in its own isolated space |
| What is shared | Nothing: each app has its own instance and bill | One operating system, one kernel, and one container runtime |
| Extra software | None | A container runtime (Docker) and the ECS agent |
| Use it when | A single app needs a whole server to itself | You run many containers and want ECS to place them |

#### The ECS agent

The ECS agent is a small program on each host. It is the bridge between the ECS service and the instance.

1. It registers the instance with a cluster, using the cluster name in `/etc/ecs/ecs.config`.
2. It reports the instance's free CPU and memory to ECS.
3. It starts, stops, and monitors containers when ECS asks.

An instance without the agent is invisible to ECS. The ECS-optimized AMI comes with the agent and Docker already installed. The instance also needs an IAM role with the `AmazonEC2ContainerServiceforEC2Role` policy.

#### Who does what

| Job | Who does it |
|:---|:---|
| Choose a host for each container, replace failed containers | ECS |
| Replace a failed EC2 instance, add instances when busy | The Auto Scaling group |
| Patch the operating system, update Docker and the agent | You, by moving to a newer ECS-optimized AMI |

#### When to use each compute option

| Choice | Use it when | Example |
|:---|:---|:---|
| EC2 container hosts | You need control of the server, GPUs, or cheap steady capacity. | 20 copies of an API running all day on a few large instances. |
| Fargate | You do not want to patch or scale servers. | A web API whose load goes up and down. |

#### Key takeaways

- **A new EC2 instance never appears in the cluster:** Check that the ECS agent is running. Then check `ECS_CLUSTER` in `/etc/ecs/ecs.config` and the instance role.
- **A security team asks who patches the container hosts:** Your team does. Replace the instances with the latest ECS-optimized AMI regularly.
- **A team wants no server work at all:** Use Fargate. ECS still orchestrates, but AWS runs the hosts.

---

### Words to know

| Term | Plain meaning |
|:---|:---|
| Container image | A packaged app with everything it needs to run. See [images in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/04_DockerImage/04_01_Introduction.md). |
| Container registry | An online store for container images. Docker Hub is one. Amazon ECR is AWS's. |
| Amazon ECR | Amazon Elastic Container Registry, AWS's private registry for container images. |
| Repository | A folder in ECR that holds every version of one image, such as `my-web-api`. |
| Image tag | A label for one version of an image, such as `1.0`. See [tags in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/03_DockerRun/01_Tag.md). |
| Tag immutability | An ECR setting that stops anyone from pushing a new image under a tag that already exists. |
| Lifecycle policy | An ECR rule that deletes old images automatically. |
| AWS KMS | AWS Key Management Service, which stores and controls encryption keys. |
| IAM | AWS Identity and Access Management, which decides who may do what in an AWS account. |
| AMI | Amazon Machine Image: the starting disk image an EC2 instance boots from, with its operating system. |
| Container host | A server that runs containers. On ECS, an EC2 instance that does this is also called a *container instance*. |
| Container runtime | The software that starts and runs containers on a host, such as Docker. |
| Kernel | The core of the operating system. See [the OS kernel in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/01_02_OSKernal.md). |
| ECS agent | The program on each container host that connects it to ECS. Its full name is the *Amazon ECS container agent*. |
| ECS-optimized AMI | An AMI from AWS with the ECS agent and Docker already installed. |
| Cluster | A named group of container hosts (or Fargate capacity) that ECS places containers on. |
| Instance role | An IAM role attached to an EC2 instance, which gives programs on it AWS permissions. |
| User data | A script that EC2 runs once when an instance first boots. |
| Auto Scaling group | An EC2 feature that keeps a chosen number of instances running and adds or removes them. |
| Network mode | The task definition setting that decides how a task's containers get network access. |

---

### 1. Amazon ECR: where the images live

Amazon ECR is AWS's private storage for container images. You push an image to ECR once, and every server that needs it pulls a copy from there.

#### The running example

This lesson uses the same project as [Lesson 6](06-intro-to-ecs.md#the-running-example). You run MyWebApi, the .NET web API from your Docker practice, packed into an image called `my-web-api`. Your ECS cluster is called `demo-cluster`. It has three `t3.medium` EC2 instances (2 vCPU and 4 GiB of memory each). Everything runs in the AWS region `us-east-1`, AWS's group of data centres in North Virginia, USA.

This lesson follows the image from your laptop, into ECR, and onto those three instances.

#### What a registry does

A registry is like a library for images. You put a book on the shelf once. Any branch (any server) can borrow a copy whenever it needs one. ECR is AWS's library, private to your account.

![How Amazon ECR fits between your code and the places that run containers](../images/08-ecr-how-it-works.png)

*Source: [aws.amazon.com/ecr](https://aws.amazon.com/ecr/). You build an image, store it in ECR, and ECS, EKS, or your own servers pull it.*

| What ECR gives you | What it means for `my-web-api` |
|:---|:---|
| Versions through tags | You push `my-web-api:1.0` today and `my-web-api:1.1` next week. Both stay in the repository, so you can roll back. |
| Encryption at rest | ECR always encrypts stored images. By default it uses keys AWS manages (AES-256). You can pick a KMS key if your company must control the key. |
| Compressed layers | ECR stores the image's layers compressed, so storage and downloads are smaller. |
| Access control with IAM | Your build server may push. The EC2 instances may only pull. |
| Image scanning | ECR can check each pushed image for known security holes. |
| Lifecycle policies | "Keep only the last 10 images" stops old versions from adding to the storage bill. |

**Tag immutability** deserves a closer look. Without it, someone can push a new image as `1.0`, and two servers may run different code under the same tag. With immutability turned on, ECR refuses the second push, so `1.0` always means one exact image.

#### Pushing an image to ECR

The flow from your laptop to a running container:

```mermaid
sequenceDiagram
    participant You as You (laptop, Docker)
    participant ECR as Amazon ECR<br/>(us-east-1)
    participant ECS as Amazon ECS
    participant Host as EC2 container host
    You->>ECR: docker push my-web-api:1.0
    You->>ECS: Run 6 copies of my-web-api:1.0
    ECS->>Host: Start 2 copies here
    Host->>ECR: Pull my-web-api:1.0
    Host->>Host: Docker starts 2 containers
```

The commands you run on your laptop, in PowerShell:

```powershell
# create-repository: make the my-web-api repository in ECR (in us-east-1)
# --image-tag-mutability IMMUTABLE: refuse any push that reuses an existing tag
# --image-scanning-configuration scanOnPush=true: scan each image for known security holes when it arrives
aws ecr create-repository --repository-name my-web-api --image-tag-mutability IMMUTABLE --image-scanning-configuration scanOnPush=true --region us-east-1

# get-login-password: get a temporary password (valid 12 hours) for ECR
# docker login: give that password to Docker; the user name is always AWS
# the address is your registry: <account-id>.dkr.ecr.<region>.amazonaws.com
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin 123456789012.dkr.ecr.us-east-1.amazonaws.com

# docker tag: give the local image a second name that includes the ECR address and the version 1.0
docker tag my-web-api:latest 123456789012.dkr.ecr.us-east-1.amazonaws.com/my-web-api:1.0

# docker push: upload the image to the my-web-api repository
docker push 123456789012.dkr.ecr.us-east-1.amazonaws.com/my-web-api:1.0
```

The image name in the task definition is that same full address. You build the image itself as in [building an image in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/04_DockerImage/04_03_Docker_CreateImage.md).

> **Remember this:** ECR stores the images. ECS never stores them; each host pulls them from ECR.

---

### 2. From one app per server to a container host

An EC2 container host is an ordinary EC2 instance that also runs a container runtime. That lets one instance run many separate containers side by side on one operating system.

#### Traditional EC2: one app per instance

Before containers, you launched one EC2 instance per app. You picked an AMI (the operating system), then installed the app on it. A second app got a second instance. Each instance had its own operating system to patch and its own bill, even if the app used 10% of it.

This is like giving every employee their own building.

#### An EC2 container host: many containers per instance

A container host is still a normal EC2 instance with its own operating system. On top of the operating system runs a *container runtime*, such as Docker. The runtime lets the instance run many containers at once.

This is like an office building with many locked offices. Everyone shares the building, the lifts, and the power. Each office is still private.

```mermaid
flowchart TB
    subgraph HOST["One EC2 instance: t3.medium in us-east-1"]
        direction TB
        OS["Operating system: Amazon Linux 2023<br/>one kernel, shared by all containers"]
        RT["Container runtime: Docker"]
        AG["ECS agent"]
        C1["Container: my-web-api copy 1"]
        C2["Container: my-web-api copy 2"]
        OS --> RT
        RT --> C1
        RT --> C2
        OS --> AG
    end
    classDef base fill:#3d444d,stroke:#8b949e,color:#ffffff
    classDef ctr fill:#1f6feb,stroke:#58a6ff,color:#ffffff
    class OS,RT,AG base
    class C1,C2 ctr
```

| What the containers share | What each container keeps to itself |
|:---|:---|
| The instance's CPU and memory | Its own files (from its image) |
| One operating system and one kernel | Its own processes, which other containers cannot see |
| One container runtime | Its own network settings, depending on the network mode |

**Warning:** All containers on one host share one kernel. A serious bug in the kernel can let one container affect the others. Do not put untrusted code from different customers on the same host. Fargate gives each task its own kernel instead ([Lesson 7](07-intro-to-fargate.md#what-else-is-different-on-fargate)).

#### Two copies on one host: ports

Two copies of MyWebApi on one host both listen on port 8080 inside their containers. They cannot both take port 8080 on the instance itself. The task definition's *network mode* decides how ECS solves this. Port mapping works as in [port mapping in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/03_DockerRun/02_PortMapping.md).

| Docker on one machine | ECS on an EC2 host | Use it when |
|:---|:---|:---|
| `docker run -p 8080:8080` | `bridge` mode with a fixed host port: only one copy fits per host | You run one copy per host |
| `docker run -p 8080` (Docker picks a free port) | `bridge` mode with host port `0`: ECS picks a free port for each copy | Several copies share a host behind a load balancer |
| No direct equivalent | `awsvpc` mode: each task gets its own private IP address, like on Fargate | Each task needs its own IP address and security group |

On EC2, `bridge` is the default network mode for Linux. Fargate allows only `awsvpc`.

> **Remember this:** A container host is an EC2 instance plus a container runtime plus the ECS agent. Its containers share one kernel.

---

### 3. A cluster of container hosts

A cluster is a named group of container hosts. ECS treats the group as one pool of CPU and memory and decides which host runs each container.

![Amazon ECS in the middle: developers and operators on the left, compute options and other AWS services on the right, ECR feeding the images](../images/08-ecs-how-it-works.png)

*Source: [aws.amazon.com/ecs](https://aws.amazon.com/ecs/). EC2 is one of several places ECS can run containers. Fargate is another, and ECR supplies the images to all of them.*

#### How ECS picks a host

A cluster is a team of container hosts. You do not tell each host what to run. You tell ECS "run 6 copies of `my-web-api:1.0`". ECS then looks at each host's free CPU and memory and chooses where each copy goes (this is called *task placement*).

```mermaid
flowchart TB
    ECS["Amazon ECS<br/>wants 6 copies of my-web-api"]
    subgraph CL["Cluster demo-cluster, us-east-1"]
        direction LR
        A["Host A<br/>ECS agent<br/>copy 1, copy 2"]
        B["Host B<br/>ECS agent<br/>copy 3, copy 4"]
        C["Host C<br/>ECS agent<br/>copy 5, copy 6"]
    end
    ECS --> A
    ECS --> B
    ECS --> C
    classDef aws fill:#1f6feb,stroke:#58a6ff,color:#ffffff
    classDef host fill:#9a6700,stroke:#d29922,color:#ffffff
    class ECS aws
    class A,B,C host
```

A later lesson covers placement strategies, such as spreading copies across Availability Zones.

#### What happens when something fails

Two different things can fail, and two different AWS features fix them:

| What fails | Who notices | What happens |
|:---|:---|:---|
| One container crashes | The ECS service | ECS starts a new copy, on the same host or another one. |
| A whole host stops | The ECS service, then the Auto Scaling group | ECS starts the lost copies on the other hosts, if they have room. The Auto Scaling group launches a new instance to replace the dead one. |

ECS itself never launches EC2 instances. Without an Auto Scaling group, a dead host stays dead and the cluster has less room. [Lesson 6](06-intro-to-ecs.md#4-scaling-the-ec2-instances) shows how to set up that group.

> **Remember this:** ECS replaces containers. The Auto Scaling group replaces instances.

---

### 4. The ECS agent

The ECS agent runs on each EC2 container host and acts as a bridge between the ECS service and the instance. It lets ECS start, stop, and monitor containers on that instance.

#### The bridge between ECS and the instance

ECS itself runs in AWS's own systems, not on your instance. The agent is the piece on your side that ECS talks to. It is like a site supervisor on a building site. Head office (ECS) sends instructions, and the supervisor (the agent) carries them out on site and reports back.

| The agent's job | What it means |
|:---|:---|
| Register the instance | It tells ECS "I belong to `demo-cluster`", so the instance appears in the cluster. |
| Report room | It tells ECS how much CPU and memory is free, so ECS knows what fits. |
| Start and stop containers | When ECS says "start 2 copies here", the agent pulls the image from ECR and asks Docker to start them. |
| Monitor containers | It reports each container's state back to ECS, so ECS knows when one has stopped. |

The agent is open source and itself runs as a Docker container named `ecs-agent`. A Linux service called `ecs` starts it when the instance boots.

#### How an instance joins a cluster

```mermaid
sequenceDiagram
    participant You as You (console or CLI)
    participant EC2 as New EC2 instance
    participant Agent as ECS agent
    participant ECS as Amazon ECS
    You->>EC2: Launch with the ECS-optimized AMI,<br/>an instance role, and user data
    EC2->>EC2: User data writes ECS_CLUSTER=demo-cluster<br/>to /etc/ecs/ecs.config
    EC2->>Agent: The ecs service starts the agent
    Agent->>Agent: Read /etc/ecs/ecs.config
    Agent->>ECS: Register me in demo-cluster (using the instance role)
    ECS-->>Agent: Registered
```

Three things must be in place. If any is missing, the instance never shows up in the cluster.

| What | Where it lives | Why it is needed |
|:---|:---|:---|
| The ECS agent and Docker | Installed on the instance. The ECS-optimized AMI already has both. | No agent means no bridge to ECS. |
| The cluster name | The file `/etc/ecs/ecs.config` on the instance | Without it, the agent joins a cluster named `default`. |
| An instance role | IAM, attached to the instance. AWS calls it `ecsInstanceRole` in its examples. | It must include the AWS policy `AmazonEC2ContainerServiceforEC2Role`, or the agent may not talk to ECS or pull from ECR. |

The user data script you give EC2 at launch, which writes the cluster name:

```bash
#!/bin/bash
# EC2 runs this once at first boot, as the root user
# Write the cluster name into the agent's settings file, so the agent joins demo-cluster
echo "ECS_CLUSTER=demo-cluster" >> /etc/ecs/ecs.config
```

When ECS creates the Auto Scaling group for you ([Lesson 6](06-intro-to-ecs.md#option-1-let-ecs-create-and-manage-the-group)), it sets all three up. You do them yourself only when you build your own launch template.

#### Finding the ECS-optimized AMI

AWS publishes the current AMI ID in AWS Systems Manager, so you do not need to search the EC2 console ([command in Lesson 6](06-intro-to-ecs.md#my-notes--practice)). In the EC2 console you can also find these AMIs under **AMIs**, then **Public images**, by searching for `amazon-linux-2023-ami-ecs`.

#### Checking the agent on a host

After you connect to a host (for example with Session Manager in AWS Systems Manager), you can check the agent:

```bash
# Show whether the ecs service, which starts the agent, is running
sudo systemctl status ecs

# Ask the agent about itself on its local port 51678
# The answer names the cluster, the instance's ID in ECS, and the agent version
curl -s http://localhost:51678/v1/metadata
```

Example output:

```text
{"Cluster":"demo-cluster","ContainerInstanceArn":"arn:aws:ecs:us-east-1:123456789012:container-instance/demo-cluster/1a2b3c4d5e6f","Version":"Amazon ECS Agent - v1.x.x"}
```

> **Remember this:** No agent, no ECS. The agent needs the cluster name in `/etc/ecs/ecs.config` and an instance role.

---

### 5. Looking after the hosts

ECS manages your containers, not the EC2 instances under them. You keep each instance patched, up to date, and sized correctly, just like any other EC2 instance.

| Your job on EC2 hosts | How to do it |
|:---|:---|
| Patch the operating system | Replace instances with the newest ECS-optimized AMI. AWS releases new versions often. |
| Keep Docker and the agent up to date | The newest AMI includes the newest agent and Docker, so replacing instances does both. |
| Add or remove instances | Use an Auto Scaling group, ideally managed by ECS ([Lesson 6](06-intro-to-ecs.md#4-scaling-the-ec2-instances)). |
| Leave spare room | Keep some free CPU and memory, so a new copy or a replacement has somewhere to start. |
| Control what the host may do | Give the instance role only the permissions the agent needs. Give your app its own permissions through a *task role*, covered in a later lesson. |

Replacing instances is safer than patching them in place. You start a new instance from the new AMI, let ECS move the containers onto it, and then stop the old one. This is like swapping in a fresh car rather than repairing the old one on the motorway.

**Warning:** A host that is never replaced keeps old security holes. The Amazon Linux 2 ECS-optimized AMI reached end of support on June 30, 2026, so hosts still on it no longer get fixes.

#### EC2 hosts or Fargate

Many teams do not want this work. On Fargate, AWS runs the hosts, and you set CPU and memory per task instead ([Lesson 7](07-intro-to-fargate.md#ec2-versus-fargate)).

| | ECS on EC2 container hosts | ECS on Fargate |
|:---|:---|:---|
| ECS agent | You make sure it runs on every instance | AWS runs it; you never see it |
| Operating system patches | You, by replacing instances | AWS |
| Containers per kernel | Many containers share one kernel | One task per kernel |
| Server access, GPUs, custom AMIs | Yes | No |
| Use it when | You need control of the server or cheap steady capacity | You want no server work |

> **Remember this:** EC2 hosts give you control and give you the chores. Fargate removes the chores.

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "ECS stores my images." | Amazon ECR stores the images. ECS tells each host which image to pull. |
| "Any EC2 instance in my account can run ECS containers." | Only instances that run the ECS agent, have the instance role, and are registered to the cluster. |
| "ECS replaces a dead EC2 instance." | ECS moves the containers. The Auto Scaling group replaces the instance. |
| "Containers on one host each have their own operating system." | They share one operating system and one kernel. Each container only has its own files and processes. |
| "If I forget the cluster name, the instance joins no cluster." | The agent joins the cluster named `default`. If that cluster does not exist, registration fails. |
| "AWS patches my EC2 container hosts because ECS manages them." | ECS manages the containers, not the instances. You patch the instances, or use Fargate. |

---

### Test yourself

<details>
<summary>1. You launch an EC2 instance from the ECS-optimized AMI, but it never appears in demo-cluster. Name three things to check.</summary>

Check that `/etc/ecs/ecs.config` contains `ECS_CLUSTER=demo-cluster`. Check that the instance has an instance role with `AmazonEC2ContainerServiceforEC2Role`. Check that the `ecs` service and the agent are running.
</details>

<details>
<summary>2. Two copies of an app both listen on port 8080 and run on one EC2 host in bridge mode. How can both run?</summary>

Set the host port to `0` in the task definition. ECS then picks a different free port on the instance for each copy.
</details>

<details>
<summary>3. A container host crashes. What does ECS do, and what does the Auto Scaling group do?</summary>

ECS starts the lost containers on the other hosts, if they have room. The Auto Scaling group launches a new instance to replace the failed one.
</details>

<details>
<summary>4. Why does tag immutability matter in ECR?</summary>

Without it, someone can push different code under an existing tag such as `1.0`. Servers could then run different code under the same name. Immutability makes each tag point to one exact image.
</details>

---

### Practical notes

#### Cost

- You pay for each EC2 host per second while it runs, even if no containers run on it.
- ECR charges per GB stored each month and for data sent out of the region. Lifecycle policies keep the bill small.
- Hosts pull images from ECR in the same region at no data transfer charge. Pulls through a NAT gateway still pay the NAT gateway's per-GB fee.

#### Security

- Give the instance role only `AmazonEC2ContainerServiceforEC2Role`. Put your app's own permissions in a task role.
- Turn on scan on push and tag immutability for every repository.
- Never run containers from different customers on one host. They share a kernel.

#### Real-world pitfalls

- An instance launched from a plain Amazon Linux AMI has no agent, so it never joins the cluster.
- A cluster with no spare room cannot place new copies. Those tasks wait in a `PROVISIONING` or `PENDING` state.
- Long-lived hosts drift behind on patches. Replace them on a schedule.

---

## My notes / practice

These tasks need the AWS CLI and Docker on your laptop.

- [ ] **Create an ECR repository and push MyWebApi.** Build the image first from the Dockerfile in your MyWebApi sample app, and name it `my-web-api`. Then run the four commands from [Pushing an image to ECR](#pushing-an-image-to-ecr), with your own account ID in place of `123456789012`.

  **Warning:** ECR bills a small amount per GB per month for stored images until you delete them.
- [ ] **Look at the image in ECR.**

  ```powershell
  # describe-images: list the images in the repository, with tags, size, and push time
  aws ecr describe-images --repository-name my-web-api --region us-east-1
  ```

  Then open the ECR console, choose **Private registry**, then **Repositories**, then `my-web-api`. Note the tag `1.0` and the scan result.
- [ ] **Prove that tag immutability works.** Run the `docker push` command for `1.0` again after changing the image. ECR refuses it with an error that the tag already exists.
- [ ] **Find the ECS-optimized AMI in the console.** Open the EC2 console, choose **AMIs**, switch the filter to **Public images**, and search for `amazon-linux-2023-ami-ecs`. Do not launch it. This is free.
- [ ] **Clean up.** Delete the repository and every image in it:

  ```powershell
  # delete-repository: delete the my-web-api repository
  # --force: also delete the images inside it (without this flag, a repository with images cannot be deleted)
  aws ecr delete-repository --repository-name my-web-api --force --region us-east-1
  ```

  Remove the local copies too, so they do not use disk space:

  ```powershell
  # docker rmi: delete the two local image names you created
  docker rmi 123456789012.dkr.ecr.us-east-1.amazonaws.com/my-web-api:1.0 my-web-api:latest
  ```

---

## FAQ

**Q1. What is "Amazon ECR"?**
Amazon ECR (Elastic Container Registry) is AWS's private store for container images. ECS, EKS, and your own servers pull images from it.

**Q2. How do I keep several versions of the same image in ECR?**
Push each version with its own tag, such as `1.0` and `1.1`, into the same repository. Turn on tag immutability so a tag can never point to different code.

**Q3. Are images stored in ECR encrypted?**
Yes, always. ECR uses AES-256 encryption with keys AWS manages by default. You can choose an AWS KMS key instead when you create the repository.

**Q4. What is an "EC2 container host"?**
An EC2 container host is an EC2 instance that runs an operating system, a container runtime such as Docker, and the ECS agent. ECS can place containers on it.

**Q5. Do containers on the same EC2 host share an operating system?**
Yes. They share one operating system and one kernel, but each container has its own files and processes. That is why one host can run many containers cheaply.

**Q6. What does the "ECS agent" do?**
The ECS agent is the bridge between ECS and the instance. It registers the instance with a cluster, reports free CPU and memory, and starts, stops, and monitors containers when ECS asks.

**Q7. How does an EC2 instance know which ECS cluster to join?**
The agent reads `ECS_CLUSTER` from the file `/etc/ecs/ecs.config` on the instance. You usually write that line with a user data script at launch. Without it, the agent joins the cluster named `default`.

**Q8. Where do I get an EC2 image with the ECS agent already installed?**
Use the Amazon ECS-optimized AMI from AWS. Get its current ID from AWS Systems Manager, or search for `amazon-linux-2023-ami-ecs` under public AMIs in the EC2 console.

**Q9. Who patches the EC2 instances in an ECS cluster?**
You do. Replace the instances regularly with the newest ECS-optimized AMI, which brings a patched operating system, Docker, and agent together.

**Q10. Does ECS replace an EC2 instance that fails?**
No. ECS restarts the lost containers on other hosts. An Auto Scaling group replaces the instance itself.

**Q11. (Real world) A teammate launched an EC2 instance for the cluster, but it never shows up in ECS. How do you help?**
Check that the instance used the ECS-optimized AMI, so the agent is installed and running. Then check `ECS_CLUSTER` in `/etc/ecs/ecs.config` and that the instance role includes `AmazonEC2ContainerServiceforEC2Role`.

**Q12. (Real world) A security auditor asks who patches the servers behind your ECS containers. How do you answer?**
On EC2 container hosts, our team does, by replacing instances with the newest ECS-optimized AMI on a schedule. On Fargate, AWS patches the hosts.

**Q13. (Real world) A team lead says the team spends too much time on server upkeep for the ECS cluster. What do you suggest?**
Move the services to Fargate, where AWS runs and patches the hosts. ECS still does the orchestration, and the team only sets CPU and memory per task.

---

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 7: Intro to Fargate](07-intro-to-fargate.md) | [Course index](../README.md) | Lesson 9 (notes not written yet) |
