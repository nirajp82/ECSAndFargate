# Lesson 8 — EC2 Container Hosts

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 2:** ECS &nbsp;·&nbsp; **Completed:** November 27, 2026

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 7: Intro to Fargate](07-intro-to-fargate.md) | [Course index](../README.md) | [Lesson 9: Configure VPC and Networking →](09-configure-vpc-and-networking.md) |

---

**On this page**

| Section | What it covers |
|:---|:---|
| [Revision summary](#revision-summary) | The whole lesson on one screen |
| [Words to know](#words-to-know) | Every term, in plain words |
| [1. Amazon ECR: where the images live](#1-amazon-ecr-where-the-images-live) | What a registry does, tags, encryption, access, and pushing an image |
| [2. From one app per server to a container instance](#2-from-one-app-per-server-to-a-container-instance) | Traditional EC2 versus a container instance, and what containers share |
| [3. A cluster of container instances](#3-a-cluster-of-container-instances) | How ECS picks a host, and what happens when a host fails |
| [4. The ECS agent](#4-the-ecs-agent) | The bridge between ECS and each instance, and how an instance joins a cluster |
| [5. Looking after the hosts](#5-looking-after-the-hosts) | Patching, the agent, scaling, and the Fargate alternative |
| [Common mix-ups](#common-mix-ups) | Wrong ideas beginners often have |
| [Test yourself](#test-yourself) | Four quiz questions |
| [Practical notes](#practical-notes) | Cost, security, and pitfalls |
| [My notes / practice](#my-notes--practice) | Hands-on tasks |

---

### Revision summary

#### Amazon ECR

Amazon ECR (Elastic Container Registry) is AWS's private store for container images. You push an image to ECR once, and every host that needs it pulls a copy.

| Feature | What it does |
|:---|:---|
| Repositories | One repository per app, such as `my-web-api`, in one account and region. |
| Tags | Each version gets a label, such as `1.0` or `1.1`. *Tag immutability* stops anyone from reusing a tag. |
| Encryption | Images are always encrypted at rest, by default with AWS-managed AES-256 keys. You can choose an AWS KMS key instead. |
| Access control | IAM policies decide who can push and pull. |
| Lifecycle policies | Rules that delete old images automatically, such as "keep the last 10". |

To push, you log Docker in with `aws ecr get-login-password`, tag the image with the repository address, and run `docker push`.

#### EC2 container instances

An EC2 container instance is an EC2 instance that runs a container runtime (Docker) and the ECS agent. One host runs many containers that share its operating system and kernel.

| | Traditional EC2 | EC2 container instance |
|:---|:---|:---|
| What runs on one instance | One app, installed straight on the OS | Many containers, each isolated |
| What is shared | Nothing: each app has its own instance and bill | One OS, one kernel, one container runtime |
| Use it when | A single app needs a whole server to itself | You run many containers and want ECS to place them |

#### The ECS agent

The ECS agent runs on each EC2 container instance and acts as a bridge between the ECS service and the instance. It lets ECS start, stop, and monitor containers on that instance.

1. It registers the instance with the cluster named in `/etc/ecs/ecs.config`.
2. It reports the instance's free CPU and memory to ECS.
3. It starts, stops, and monitors containers when ECS asks.

An instance without the agent is invisible to ECS. The ECS-optimized AMI includes the agent and Docker. The instance also needs an IAM role with the `AmazonEC2ContainerServiceforEC2Role` policy.

#### Who does what

| Job | Who does it |
|:---|:---|
| Choose a host for each container, replace failed containers | ECS |
| Replace a failed EC2 instance, add instances when busy | The Auto Scaling group |
| Patch the OS, update Docker and the agent | You, by moving to a newer ECS-optimized AMI |

#### When to use each compute option

| Choice | Use it when | Example |
|:---|:---|:---|
| EC2 container instances | You need control of the server, GPUs, or cheap steady capacity. | 20 copies of an API running all day on a few large instances. |
| Fargate | You do not want to patch or scale servers. | A web API whose load goes up and down. |

#### Key takeaways

- **A new EC2 instance never appears in the cluster:** Check that the ECS agent is running. Then check `ECS_CLUSTER` in `/etc/ecs/ecs.config` and the instance role.
- **A security auditor asks who patches the container instances:** Your team does. Replace the instances with the latest ECS-optimized AMI regularly.
- **A team spends too much time on server upkeep:** Use Fargate. ECS still orchestrates, but AWS runs the hosts.

---

### Words to know

| Term | Plain meaning |
|:---|:---|
| Container image | A packaged app with everything it needs to run. See [images in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/04_DockerImage/04_01_Introduction.md). |
| Container registry | An online store for container images. Docker Hub is one. Amazon ECR is AWS's. |
| Repository | A folder in ECR that holds every version of one image, such as `my-web-api`. |
| Image tag | A label for one version of an image, such as `1.0`. See [tags in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/03_DockerRun/01_Tag.md). |
| Tag immutability | An ECR setting that stops anyone from pushing a new image under a tag that already exists. |
| Lifecycle policy | An ECR rule that deletes old images automatically. |
| AWS KMS | AWS Key Management Service, which stores and controls encryption keys. |
| IAM | AWS Identity and Access Management, which decides who may do what in an AWS account. |
| AMI | Amazon Machine Image: the starting disk image an EC2 instance boots from, with its operating system. |
| Container instance | An EC2 instance that runs the ECS container agent and is registered to a cluster. Your tasks run on it. It is also called a container host. |
| Container runtime | The software that starts and runs containers on a host, such as Docker. |
| Kernel | The core of the operating system. See [the OS kernel in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/01_02_OSKernal.md). |
| ECS agent | The program on each container instance that connects it to ECS. Its full name is the *Amazon ECS container agent*. |
| ECS-optimized AMI | An AMI from AWS with the ECS agent and Docker already installed. |
| Cluster | A named group of container instances (or Fargate capacity) that ECS places containers on. |
| Instance role | An IAM role attached to an EC2 instance, which gives programs on it AWS permissions. |
| User data | A script that EC2 runs once when an instance first boots. |
| Auto Scaling group | An EC2 feature that keeps between a minimum and a maximum number of instances running. If an instance fails, it starts a replacement. |
| Network mode | The task definition setting that decides how a task's containers get network access. |

---

### 1. Amazon ECR: where the images live

Amazon ECR is AWS's private storage for container images, inside your own AWS account. You push an image to ECR once, and every server that needs it pulls a copy from there.

This lesson uses the project from [Lesson 6](06-intro-to-ecs.md#the-running-example). The image is `my-web-api` (MyWebApi from your Docker practice). The cluster `demo-cluster` has three `t3.medium` EC2 instances in `us-east-1`. It follows the image from your laptop, into ECR, and onto those instances.

A registry is like a library. You put a book on the shelf once, and any branch (any server) can borrow a copy.

![How Amazon ECR fits between your code and the places that run containers](../images/08-ecr-how-it-works.png)

*Source: [aws.amazon.com/ecr](https://aws.amazon.com/ecr/). You build an image, store it in ECR, and ECS, EKS, or your own servers pull it.*

| What ECR gives you | What it means for `my-web-api` |
|:---|:---|
| Versions through tags | You push `my-web-api:1.0` today and `1.1` next week. Both stay, so you can roll back. |
| Encryption at rest | Always on, with AWS-managed AES-256 keys by default. Pick a KMS key if your company must control the key. |
| Compressed layers | Storage and downloads are smaller. |
| Access control with IAM | Your build server may push. The EC2 instances may only pull. |
| Image scanning | ECR can check each pushed image for known security holes. |
| Lifecycle policies | "Keep only the last 10 images" stops old versions from adding to the storage bill. |

**Tag immutability** matters most. Without it, someone can push a new image as `1.0`, and two servers may run different code under the same tag. With it turned on, ECR refuses the second push.

#### Pushing an image to ECR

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

#### Let's follow the image from your laptop to a host

1. **You** build `my-web-api:latest` on your laptop with Docker.
2. **You** give it a second name with the ECR address and the tag `1.0` (`docker tag`).
3. **You** push it. **ECR** stores the layers in the `my-web-api` repository, in your account in `us-east-1`, and scans the image.
4. **You** tell ECS to run the image `123456789012.dkr.ecr.us-east-1.amazonaws.com/my-web-api:1.0`.
5. **The ECS agent** on a host signs in to ECR with the instance role, and pulls only the layers the host does not already have.
6. **Docker** on the host starts the container.

The task definition names the image by that same full address. You build the image as in [building an image in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/04_DockerImage/04_03_Docker_CreateImage.md).

---

### 2. From one app per server to a container instance

An EC2 container instance is an ordinary EC2 instance that also runs a container runtime. That lets one instance run many separate containers side by side on one operating system.

Before containers, each app got its own EC2 instance. Each one had its own OS to patch and its own bill, even if the app used 10% of it. That is like giving every employee their own building. A container instance is like an office building with many locked offices: everyone shares the building and the power, but each office is private.

![Containerized applications: apps A to F on Docker, on one host operating system, on the infrastructure](../images/05-docker-containers.png)

*Source: [docker.com: What is a container?](https://www.docker.com/resources/what-container/). On an EC2 container instance, "Infrastructure" is the EC2 instance (for example a t3.medium), and the host operating system is Amazon Linux 2023. The apps are your containers, such as two copies of my-web-api. The ECS agent is one more container in that row. It takes instructions from Amazon ECS and asks Docker to start and stop the others.*

| What the containers share | What each container keeps to itself |
|:---|:---|
| The instance's CPU and memory | Its own files (from its image) |
| One operating system and one kernel | Its own processes, which other containers cannot see |
| One container runtime | Its own network settings, depending on the network mode |

**Warning:** All containers on one host share one kernel. A serious kernel bug can let one container affect the others, so do not put untrusted code from different customers on the same host. Fargate gives each task its own kernel instead ([Lesson 7](07-intro-to-fargate.md#what-else-is-different-on-fargate)).

#### Two copies on one host: ports

Two copies of MyWebApi both listen on port 8080 inside their containers, but they cannot both take port 8080 on the instance. The task definition's *network mode* decides how ECS solves this. Port mapping works as in [port mapping in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/03_DockerRun/02_PortMapping.md).

| Docker on one host | ECS on an EC2 host | Use it when |
|:---|:---|:---|
| `docker run -p 8080:8080` | `bridge` mode with a fixed host port: only one copy fits per host | You run one copy per host |
| `docker run -p 8080` (Docker picks a free port) | `bridge` mode with host port `0`: ECS picks a free port for each copy | Several copies share a host behind a load balancer |
| No direct equivalent | `awsvpc` mode: each task gets its own private IP address, like on Fargate | Each task needs its own IP address and security group |

On EC2, `bridge` is the default network mode for Linux. Fargate allows only `awsvpc`.

---

### 3. A cluster of container instances

A cluster is a named group of container instances. ECS treats the group as one pool of CPU and memory and decides which host runs each container.

![Amazon ECS in the middle: developers and operators on the left, compute options and other AWS services on the right, ECR feeding the images](../images/08-ecs-how-it-works.png)

*Source: [aws.amazon.com/ecs](https://aws.amazon.com/ecs/). EC2 is one of several places ECS can run containers. Fargate is another, and ECR supplies the images to all of them.*

You do not tell each host what to run. You tell ECS "run 6 copies of `my-web-api:1.0`". ECS looks at each host's free CPU and memory and chooses where each copy goes (this is called *task placement*). A later lesson covers placement strategies, such as spreading copies across Availability Zones.

#### What happens when something fails

| What fails | Who notices | What happens |
|:---|:---|:---|
| One container crashes | The ECS service | ECS starts a new copy, on the same host or another one. |
| A whole host stops | The ECS service, then the Auto Scaling group | ECS starts the lost copies on other hosts with room. The Auto Scaling group launches a new instance. |

#### Let's follow what happens when a whole host stops

1. **Host B** loses power, and its agent stops reporting to ECS.
2. **ECS** marks the two copies that were on host B as stopped.
3. **ECS** sees 4 copies running instead of 6, and places 2 new copies on hosts A and C, if they have room.
4. **The Auto Scaling group** sees that host B's EC2 health check failed, and launches a replacement instance.
5. **The new instance's agent** registers with `demo-cluster`, and ECS can use its room for future copies.

**Important:** ECS replaces containers, never EC2 instances. Step 4 happens only because an Auto Scaling group exists.

Without an Auto Scaling group, a dead host stays dead and the cluster has less room. [Lesson 6](06-intro-to-ecs.md#4-scaling-the-ec2-instances) shows how to set up that group.

---

### 4. The ECS agent

The ECS agent runs on each EC2 container instance and acts as a bridge between the ECS service and the instance. It lets ECS start, stop, and monitor containers on that instance.

ECS itself runs in AWS's own systems, not on your instance. The agent is like a site supervisor: head office (ECS) sends instructions, and the supervisor carries them out on site and reports back. The agent is open source and itself runs as a Docker container named `ecs-agent`, started at boot by a Linux service called `ecs`.

![Three container instances in two Availability Zones, each running Docker with tasks and an ECS agent; every agent talks to the Agent Communication Service of Amazon ECS, which sits on the cluster management engine and its key/value store](../images/08-ecs-agent-and-control-plane.png)

*Source: [All Things Distributed: Under the Hood of Amazon EC2 Container Service](https://www.allthingsdistributed.com/2015/07/under-the-hood-of-the-amazon-ec2-container-service.html), by Werner Vogels, 2015. The orange band is Amazon ECS, which AWS runs. It keeps the state of every cluster in a key/value store, and its cluster management engine decides where tasks go. The grey boxes are your EC2 instances. On each one, Docker runs the tasks, and the ECS agent talks to ECS through its Agent Communication Service. You and your tools talk to ECS through its API. ELB is Elastic Load Balancing, which spreads user traffic across the containers.*

| The agent's job | What it means |
|:---|:---|
| Register the instance | It tells ECS "I belong to `demo-cluster`", so the instance appears in the cluster. |
| Report room | It tells ECS how much CPU and memory is free, so ECS knows what fits. |
| Start and stop containers | When ECS says "start 2 copies here", the agent pulls the image from ECR and asks Docker to start them. |
| Monitor containers | It reports each container's state back to ECS, so ECS knows when one has stopped. |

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

#### Let's follow what happens

1. **You** (or the Auto Scaling group) launch an EC2 instance from the ECS-optimized AMI, with an instance role and a user data script.
2. **EC2** runs the user data script at first boot. It writes `ECS_CLUSTER=demo-cluster` to `/etc/ecs/ecs.config`.
3. **The `ecs` Linux service** starts the ECS agent container.
4. **The agent** reads `/etc/ecs/ecs.config` and learns its cluster name.
5. **The agent** calls the ECS service, signed with the instance role's permissions: "register me in `demo-cluster`".
6. **ECS** registers the instance, and it appears under the cluster's **Infrastructure** tab, ready for tasks.

Three things must be in place, or the instance never shows up in the cluster:

| What | Where it lives | Why it is needed |
|:---|:---|:---|
| The ECS agent and Docker | Installed on the instance. The ECS-optimized AMI already has both. | No agent means no bridge to ECS. |
| The cluster name | The file `/etc/ecs/ecs.config` on the instance | Without it, the agent joins a cluster named `default`. |
| An instance role | IAM, attached to the instance. AWS calls it `ecsInstanceRole` in its examples. | It needs the AWS policy `AmazonEC2ContainerServiceforEC2Role`, or the agent may not reach ECS or pull from ECR. |

The user data script you give EC2 at launch writes the cluster name:

```bash
#!/bin/bash
# EC2 runs this once at first boot, as the root user
# Write the cluster name into the agent's settings file, so the agent joins demo-cluster
echo "ECS_CLUSTER=demo-cluster" >> /etc/ecs/ecs.config
```

When ECS creates the Auto Scaling group for you ([Lesson 6](06-intro-to-ecs.md#option-1-let-ecs-create-and-manage-the-group)), it sets up all three. You do them yourself only when you build your own launch template. To find the AMI, use the AWS Systems Manager command in [Lesson 6](06-intro-to-ecs.md#my-notes--practice), or search **Public images** under **AMIs** in the EC2 console for `amazon-linux-2023-ami-ecs`.

#### Checking the agent on a host

After you connect to a host (for example with Session Manager in AWS Systems Manager), check the agent:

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

---

### 5. Looking after the hosts

Looking after the hosts is the server work that stays with you on ECS on EC2. ECS manages the containers, not the EC2 instances under them, so you keep each instance patched, up to date, and sized correctly.

| Your job on EC2 hosts | How to do it |
|:---|:---|
| Patch the OS, and update Docker and the agent | Replace instances with the newest ECS-optimized AMI, which brings all three. AWS releases new versions often. |
| Add or remove instances | Use an Auto Scaling group, ideally managed by ECS ([Lesson 6](06-intro-to-ecs.md#4-scaling-the-ec2-instances)). |
| Leave spare room | Keep some free CPU and memory, so a new copy or a replacement has somewhere to start. |
| Control what the host may do | Give the instance role only what the agent needs. Your app gets its own permissions through a *task role* (a later lesson). |

Replacing instances is safer than patching them in place.

#### Let's follow a host replacement

1. **AWS** releases a new ECS-optimized AMI with security fixes.
2. **You** update the launch template to use the new AMI.
3. **The Auto Scaling group** starts a new instance from it, and the new instance joins the cluster.
4. **You** set the old instance to `DRAINING` in ECS. **ECS** starts its tasks' replacements on other hosts, then stops the old tasks.
5. **You** (or the group) terminate the old instance once it runs no tasks.

**Warning:** A host that is never replaced keeps old security holes. The Amazon Linux 2 ECS-optimized AMI reached end of support on June 30, 2026, so hosts still on it no longer get fixes.

#### EC2 hosts or Fargate

On Fargate, AWS runs the hosts, and you set CPU and memory per task instead ([Lesson 7](07-intro-to-fargate.md#ec2-versus-fargate)).

| | ECS on EC2 container instances | ECS on Fargate |
|:---|:---|:---|
| ECS agent | You make sure it runs on every instance | AWS runs it; you never see it |
| Operating system patches | You, by replacing instances | AWS |
| Containers per kernel | Many containers share one kernel | One task per kernel |
| Server access, GPUs, custom AMIs | Yes | No |
| Use it when | You need control of the server or cheap steady capacity | You want no server work |

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "ECS stores my images." | Amazon ECR stores the images. ECS tells each host which image to pull. |
| "Any EC2 instance in my account can run ECS containers." | Only instances that run the ECS agent, have the instance role, and are registered to the cluster. |
| "ECS replaces a dead EC2 instance." | ECS moves the containers. The Auto Scaling group replaces the instance. |
| "Containers on one host each have their own operating system." | They share one operating system and one kernel. Each container only has its own files and processes. |
| "If I forget the cluster name, the instance joins no cluster." | The agent joins the cluster named `default`. If that cluster does not exist, registration fails. |
| "AWS patches my EC2 container instances because ECS manages them." | ECS manages the containers, not the instances. You patch the instances, or use Fargate. |

---

### Test yourself

<details>
<summary>1. You launch an EC2 instance from the ECS-optimized AMI, but it never appears in demo-cluster. Name three things to check.</summary>

Check that `/etc/ecs/ecs.config` contains `ECS_CLUSTER=demo-cluster`. Check that the instance role includes `AmazonEC2ContainerServiceforEC2Role`. Check that the `ecs` service and the agent are running.
</details>

<details>
<summary>2. Two copies of an app both listen on port 8080 and run on one EC2 host in bridge mode. How can both run?</summary>

Set the host port to `0` in the task definition. ECS then picks a different free port on the instance for each copy.
</details>

<details>
<summary>3. A container instance crashes. What does ECS do, and what does the Auto Scaling group do?</summary>

ECS starts the lost containers on the other hosts, if they have room. The Auto Scaling group launches a new instance to replace the failed one.
</details>

<details>
<summary>4. Why does tag immutability matter in ECR?</summary>

Without it, someone can push different code under an existing tag such as `1.0`, so servers could run different code under the same name. Immutability makes each tag point to one exact image.
</details>

You should be able to explain these without looking:

1. How an image travels from your laptop, through ECR, onto a host.
2. How a new EC2 instance joins a cluster, and the three things it needs.
3. What ECS does and what the Auto Scaling group does when a host stops.

---

### Practical notes

#### Cost

- You pay for each EC2 host per second while it runs, even if no containers run on it.
- ECR charges per GB stored each month and for data sent out of the region. Lifecycle policies keep the bill small.
- Pulls from ECR in the same region have no data transfer charge. Pulls through a NAT gateway still pay its per-GB fee.

#### Security

- Turn on scan on push and tag immutability for every repository.

#### Real-world pitfalls

- An instance launched from a plain Amazon Linux AMI has no agent, so it never joins the cluster.
- A cluster with no spare room cannot place new copies. Those tasks wait in a `PROVISIONING` or `PENDING` state.

---

## My notes / practice

These tasks need the AWS CLI and Docker on your laptop.

- [ ] **Create an ECR repository and push MyWebApi.** Build the image from your MyWebApi sample app's Dockerfile and name it `my-web-api`. Then run the four commands from [Pushing an image to ECR](#pushing-an-image-to-ecr), with your own account ID.

  **Warning:** ECR bills a small amount per GB per month for stored images until you delete them.
- [ ] **Look at the image in ECR.**

  ```powershell
  # describe-images: list the images in the repository, with tags, size, and push time
  aws ecr describe-images --repository-name my-web-api --region us-east-1
  ```

  Then open the ECR console, choose **Private registry**, then **Repositories**, then `my-web-api`. Note the tag `1.0` and the scan result.
- [ ] **Prove that tag immutability works.** Change the image and run the `docker push` command for `1.0` again. ECR refuses it with an error that the tag already exists.
- [ ] **Find the ECS-optimized AMI in the console.** In the EC2 console, choose **AMIs**, then **Public images**, and search for `amazon-linux-2023-ami-ecs`. Do not launch it. This is free.
- [ ] **Clean up.** Delete the repository, its images, and the local copies:

  ```powershell
  # delete-repository: delete the my-web-api repository
  # --force: also delete the images inside it (without this flag, a repository with images cannot be deleted)
  aws ecr delete-repository --repository-name my-web-api --force --region us-east-1
  # docker rmi: delete the two local image names you created
  docker rmi 123456789012.dkr.ecr.us-east-1.amazonaws.com/my-web-api:1.0 my-web-api:latest
  ```

---

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 7: Intro to Fargate](07-intro-to-fargate.md) | [Course index](../README.md) | [Lesson 9: Configure VPC and Networking →](09-configure-vpc-and-networking.md) |
