# Section 1 — Introduction: summary

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 1:** Introduction &nbsp;·&nbsp; **Covers:** Lessons 4 and 5

| Previous | Course | Lessons |
|:---|:---:|---:|
| Start of course | [Course index](../README.md) | [First lesson: Intro to Microservices →](04-intro-to-microservices.md) |

This section explains why modern applications are split into small parts, and how each part is packaged so it runs the same everywhere.

We follow one application, `MyWebApi`, an online shop's web API. It starts as one big program. We split it, package it, store it, run it, and finally release a new version. At each point we say what you do, what happens, and which tool is responsible.

The main idea is simple:

**You package your application once, as an image. Any computer with a container engine can then run identical copies of it.**

---

## Learning goals

By the end of this section, you should understand:

1. **The difference between a monolith and microservices, and when to use each.** See [Stage 1](#stage-1-your-application-starts-as-one-big-program) and [Stage 2](#stage-2-you-split-the-application-into-microservices).
2. **How a new version of a service can replace the old one safely.** See [Stage 6](#stage-6-you-release-a-new-version-safely).
3. **What a container is, and the pieces around it.** See [Stage 3](#stage-3-you-package-a-service-into-an-image) and [Stage 5](#stage-5-a-host-downloads-the-image-and-runs-containers).
4. **How a container differs from a virtual machine.** See [Stage 5](#stage-5-a-host-downloads-the-image-and-runs-containers).
5. **How your code becomes a running container.** See [The whole process, step by step](#the-whole-process-step-by-step), [Stage 3](#stage-3-you-package-a-service-into-an-image) and [Stage 4](#stage-4-you-store-the-image-in-a-registry).

At the end, you will find [each goal explained in your own words](#the-five-learning-goals--explained-in-your-own-words).

---

## Important words

| Word | What it means in plain English |
|:---|:---|
| Monolith | An application built as one big program. Every feature lives in the same code and is released together. |
| Microservice | A small program that does one job, such as search or checkout. Several microservices together make up the application, and they talk to each other over the network. |
| Dockerfile | A short text file that lists, step by step, how to package your application. Think of it as the recipe. |
| Image | Your application packaged with everything it needs to run: its runtime, libraries and settings. It is a stored file, so nothing runs yet. |
| Container | One running copy of an image. One image can start many identical containers. |
| Container engine | The program that builds images and runs containers. Docker is the most common one. |
| Container host | The computer that runs the containers. On AWS, this is an EC2 instance, or a computer that AWS manages for you with Fargate. |
| Registry | An online store for images, such as Docker Hub or Amazon Elastic Container Registry (ECR). |
| Kernel | The core of an operating system. It shares out the CPU, memory and disk between programs. |
| Virtual machine (VM) | A whole computer imitated in software, with its own full operating system and its own kernel. |
| Load balancer | Receives customer requests and passes each one to a running copy of your application. |
| Deployment strategy | The plan for moving customers from the old version of a service to the new one. |

**Remember:** a Dockerfile is the recipe, an image is the packaged result, and a container is that image running.

---

## The whole process, step by step

Imagine your online shop's API, `MyWebApi`, is one big program. A bug in product recommendations keeps crashing checkout. You decide to split it up and run it in containers.

### Part 1: Splitting the application

**Step 1: Start with a monolith.** All features, such as search, recommendations and checkout, live in one program. They are released together and fail together.

**Step 2: Split out the troublesome part.** You move recommendations into its own small program, a microservice. Checkout no longer crashes when recommendations has a bug.

### Part 2: Packaging and storing it

**Step 3: Write a Dockerfile.** You write a short recipe that says which runtime the service needs and how to start it.

**Step 4: Build an image.** Docker reads the Dockerfile and produces an image: your service plus everything it needs. Nothing runs yet.

**Step 5: Push the image to a registry.** You upload the image to Amazon ECR, so any computer allowed to read it can download it.

### Part 3: Running it and updating it

**Step 6: A host pulls the image and runs containers.** A container host downloads the image. It starts as many containers from it as you need. Each container is an identical running copy.

**Step 7: Customers arrive.** A load balancer passes each customer request to one of the running containers.

**Step 8: You release version 2.** A deployment strategy moves customers from the old containers to the new ones in a planned way. A bad release is then caught early.

**Remember:** the image is built once and stored once. Every container on every host starts from that same image, which is why it runs the same everywhere.

---

## The whole process at a glance

| Stage | What you do | What happens | Who is responsible? |
|:---:|:---|:---|:---|
| 1 | Nothing yet | One big program does everything. | You, as the developer |
| 2 | Split the application | Each feature becomes its own small program. | You, as the developer |
| 3 | Write a Dockerfile and build | Docker produces an image. Nothing runs yet. | Docker (the container engine) |
| 4 | Push the image | The registry stores it. Nothing runs yet. | Amazon ECR |
| 5 | Ask a host to run it | The host pulls the image and starts containers. | Docker on the container host |
| 6 | Release a new version | Customers move from old containers to new ones. | The load balancer, following your deployment strategy |

---

### Stage 1: Your application starts as one big program

`MyWebApi` handles users, products, recommendations and checkout, all in one program. This is called a **monolith**.

Think of a restaurant kitchen where one cook does everything. It works well while the restaurant is small. But if that cook is ill, nobody eats.

#### What happens

1. **You write all features in one codebase.** Search, recommendations and checkout are parts of the same program.
2. **You release everything together.** A one-line change to search means rebuilding and releasing the whole program.
3. **The program runs as one unit.** If recommendations runs out of memory, the whole program crashes, and checkout goes down with it.
4. **To handle more traffic, you copy the whole program**, even if only search is busy.

#### Important things to remember

- **A monolith is not a mistake.** For a small team, one program is simpler to build, test and release. This is especially true while the product is still changing.
- **The trouble starts as the application grows.** One bug, one release, or one busy feature affects everything.

---

### Stage 2: You split the application into microservices

You split `MyWebApi` into small programs, each doing one job. Each small program is a **microservice**. The microservices talk to each other over the network.

With microservices, the kitchen has one cook for grills, another for salads and another for desserts. If the dessert cook is off sick, you can still order a steak.

![A monolith with users, threads, and posts in one Node.js API service, split into three separate microservices](../images/04-monolith-vs-microservices.png)

#### What happens

1. **You give each feature its own program**, such as a search service, a recommendations service and a checkout service.
2. **Each service keeps its own data.** The checkout service owns the orders database. Other services ask the checkout service for orders instead of reading its database directly.
3. **Services call each other over the network.** For example, the web page asks the recommendations service for suggestions.
4. **Each service is released, scaled and fixed on its own.**

#### What changes when you split

| Situation | Monolith | Microservices |
|:---|:---|:---|
| A bug in one part | Can bring down the whole application | Stops only that one feature |
| More traffic | Copy the whole application | Add copies of only the busy service |
| A small change | Rebuild and release everything | Release only that one service |

#### What splitting costs you

1. Calls between services go over the network, so they are slower and can fail.
2. Finding a bug is harder, because one customer request can pass through many services.
3. You have many more programs to deploy, watch and secure.

#### Which to choose

| Choice | Use it when | Example |
|:---|:---|:---|
| Monolith | The application and team are small, or the product is still changing | A three-person startup building its first version |
| Microservices | Parts must grow, change or fail on their own, and several teams work on the application | An online shop where search gets ten times more traffic than checkout |

#### Important things to remember

- **Microservices are not automatically better.** Start with a monolith, and split parts out when they clearly need it.
- **Microservices do not automatically cut the AWS bill.** Each small service has its own minimum cost. Savings come only from scaling quiet services down.

---

### Stage 3: You package a service into an image

Each microservice now needs a way to run the same on your laptop, a test computer, and AWS. A **container image** solves this. The image holds your code plus everything it needs: the .NET runtime, libraries and settings.

Think of a packed lunchbox. Everything for the meal is inside, so it does not matter whose table you eat it at.

#### What happens

1. **You write a Dockerfile** in the service's folder. It lists, step by step, how to package the service.
2. **You run `docker build`.** Docker follows the Dockerfile and produces an image.
3. **The image is saved on your computer.** It is a file. Nothing is running yet.

#### What the Dockerfile looks like

```dockerfile
# File: C:\Projects\MyWebApi\Dockerfile
# Start from Microsoft's image that can compile .NET code
FROM mcr.microsoft.com/dotnet/sdk:8.0 AS build
# Work inside the /src folder in the image
WORKDIR /src
# Copy your source code into the image
COPY . .
# Compile the app into the /app folder
RUN dotnet publish -c Release -o /app

# Start again from a smaller image that can only run .NET apps
FROM mcr.microsoft.com/dotnet/aspnet:8.0
WORKDIR /app
# Take only the compiled app from the first stage
COPY --from=build /app .
# Note that the app listens on port 8080
EXPOSE 8080
# The command that starts the app when a container starts
ENTRYPOINT ["dotnet", "MyWebApi.dll"]
```

#### Build the image

```powershell
cd C:\Projects\MyWebApi                  # go to the folder that holds the Dockerfile
docker build -t my-web-api:1.0 .         # build an image named my-web-api with the tag (version) 1.0, from this folder
docker images                            # list images on your computer; my-web-api 1.0 appears
```

Dockerfiles and `docker build` in detail: [creating an image in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/04_DockerImage/04_03_Docker_CreateImage.md).

#### Important things to remember

- **An image and a container are different things.** The image is the stored package. A container is that image running.
- **One image can start many identical containers**, just as one recipe can make many identical dishes.
- **The tag is the version.** `my-web-api:1.0` and `my-web-api:1.1` are two versions of the same image.

---

### Stage 4: You store the image in a registry

The image is on your computer, but AWS cannot reach your computer. You upload the image to a **registry**, an online store for images. On AWS, the registry is **Amazon Elastic Container Registry (ECR)**.

Think of a warehouse. You make the product once, store it in the warehouse, and every shop collects it from there.

#### What happens

1. **You create a repository in Amazon ECR.** A repository is one folder for one application's images, such as `my-web-api`.
2. **You log Docker in to Amazon ECR**, so Docker is allowed to upload.
3. **You tag the image with the repository's address**, so Docker knows where to send it.
4. **You push the image.** Amazon ECR stores it. Still nothing runs.

#### The commands

```powershell
# Create a repository named my-web-api in the Oregon Region (us-west-2)
aws ecr create-repository --repository-name my-web-api --region us-west-2

# Get a temporary password from Amazon ECR and pass it to docker login.
# 123456789012 stands for your AWS account ID.
aws ecr get-login-password --region us-west-2 | docker login --username AWS --password-stdin 123456789012.dkr.ecr.us-west-2.amazonaws.com

# Give the local image a second name: the repository's full address plus the tag
docker tag my-web-api:1.0 123456789012.dkr.ecr.us-west-2.amazonaws.com/my-web-api:1.0

# Upload the image to Amazon ECR
docker push 123456789012.dkr.ecr.us-west-2.amazonaws.com/my-web-api:1.0
```

#### Important things to remember

- **A registry only stores images.** Pushing an image starts nothing. Something must pull it and run it, which happens in Stage 5.
- **Amazon ECR is private by default.** Only people and services that your AWS Identity and Access Management (IAM) policies allow can push or pull.
- **Docker Hub is the public default.** An image name with no registry address, such as `nginx:1.27`, is downloaded from Docker Hub.

---

### Stage 5: A host downloads the image and runs containers

Now a computer must run the service. That computer is the **container host**. It needs a container engine, such as Docker.

#### What happens

1. **The host pulls the image** from Amazon ECR with `docker pull`.
2. **The host starts containers** from the image with `docker run`. You can start as many as you need.
3. **Each container runs as an isolated copy.** It has its own files and its own network address, but it shares the host's kernel.
4. **Customers reach the containers** through a load balancer, which passes each request to one of them.

```powershell
# On the container host: download the image, then start one container from it
docker pull 123456789012.dkr.ecr.us-west-2.amazonaws.com/my-web-api:1.0
docker run -d -p 80:8080 --name my-web-api 123456789012.dkr.ecr.us-west-2.amazonaws.com/my-web-api:1.0
# -d        run in the background
# -p 80:8080  send traffic arriving on the host's port 80 to port 8080 inside the container
# --name    give the container a name you can use in later commands
```

Port mapping in detail: [port mapping in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/03_DockerRun/02_PortMapping.md).

#### Why a container, and not a virtual machine?

Before containers, each service often ran in its own **virtual machine (VM)**. A VM is a whole computer imitated in software, with its own full operating system. A container shares the host's kernel instead, so it carries much less.

Think of housing. Each VM is a separate house, with its own walls, plumbing and power. Containers are flats in one building: each flat is private, but they share the building's plumbing and power.

| Containers on one host | Virtual machines on one host |
|:---|:---|
| ![Six apps run as containers on Docker, on one host operating system, on the infrastructure](../images/05-docker-containers.png) | ![Three virtual machines, each with its own guest operating system and app, run on a hypervisor on the infrastructure](../images/05-docker-virtual-machines.png) |

*Source: Docker documentation.*

On the left, all six apps share one **Host Operating System**. On the right, every app carries its own **Guest Operating System**. That extra operating system is what makes a VM heavier.

| Point | Virtual machine | Container |
|:---|:---|:---|
| Size | Gigabytes | Megabytes |
| Start time | Minutes | Seconds |
| Separation | Strong: its own kernel | Weaker: shares the host's kernel |
| Use it when | You need strong separation, or a different operating system | You want small, fast packages for each microservice |

#### Which host on AWS?

| Point | ECS on EC2 | ECS on Fargate |
|:---|:---|:---|
| Where images are stored | Amazon ECR | Amazon ECR |
| The container host | An EC2 instance that you look after | A computer that AWS looks after, which you never see |
| Use it when | You need control of the host, such as GPUs | You do not want to look after any servers |

Section 2 shows how Amazon Elastic Container Service (ECS) does the pulling and running for you.

#### Important things to remember

- **A container has no kernel of its own.** It uses the host's kernel. That is why a Linux container needs a Linux host.
- **Containers are less strongly separated than VMs**, because they share a kernel. On Fargate, AWS gives each task its own kernel, so tasks do not share one.
- **Warning:** The Amazon Linux 2 version of the ECS-optimized AMI reached end of life on June 30, 2026. Use the Amazon Linux 2023 version for new EC2 container hosts.

---

### Stage 6: You release a new version safely

You fix a bug and build version 1.1 of the image. Containers running version 1.0 are serving customers right now. You must swap them without breaking the shop.

You do not switch everyone over at once and hope. A **load balancer** moves customers from the old version to the new one in a planned way. The plan is called a **deployment strategy**.

Think of moving a shop to a new building. You can move one shelf at a time. You can open the new shop and switch the sign in one go. Or you can let a few customers try the new shop first.

#### What happens

1. **You build and push version 1.1** of the image, as in Stages 3 and 4.
2. **New containers start from version 1.1**, next to the old ones.
3. **The load balancer moves customers to the new containers**, following your deployment strategy.
4. **The old containers are stopped** once the new ones are working.
5. **If version 1.1 has a problem**, the load balancer moves customers back to version 1.0.

#### The four ways to switch

| Strategy | How customers move to the new version | Use it when |
|:---|:---|:---|
| Rolling update | Old containers are swapped for new ones a few at a time | You want the simplest release |
| Blue/green | A full new copy runs next to the old one, then everyone moves at once | You need a clean switch and a fast way back |
| Canary | A small share, such as 10%, moves first, then the rest | A few real customers should try it first |
| Linear | Equal shares move at fixed times, such as 10% every few minutes | You want a slow, steady move |

Amazon ECS supports all four.

#### Important things to remember

- **Microservices make releases smaller.** You release only the service that changed, not the whole application.
- **A deployment strategy lowers risk, but does not remove it.** Health checks and a tested way back still matter.

---

## The five learning goals — explained in your own words

**Goal 1: What is the difference between a monolith and microservices?**

"A monolith is one big program. Microservices split it into small programs, each with one job, that talk over the network. That lets each part fail, grow and change on its own, but it costs network calls and more programs to run. I start with a monolith, and split parts out when they clearly need it."

**Goal 2: How does a new version replace the old one safely?**

"A deployment strategy is the plan for moving customers from the old version to the new one. A rolling update swaps containers a few at a time. Blue/green switches everyone at once to a full new copy. Canary and linear move a small share first, so problems show up early."

**Goal 3: What is a container, and what are the pieces around it?**

"An image is my application plus everything it needs, packed together. A container is that image running, so it runs the same everywhere. The image is built from a Dockerfile and kept in a registry such as Amazon ECR. A container engine such as Docker runs it on a container host."

**Goal 4: How does a container differ from a virtual machine?**

"A virtual machine is a whole computer with its own operating system. A container shares the host's kernel, so it is far smaller and starts in seconds. I use containers for microservices, and a VM when I need strong separation or a different operating system."

**Goal 5: How does my code become a running container?**

"I write a Dockerfile, and Docker builds an image from it. I push the image to a registry such as Amazon ECR. A container host pulls the image and runs it as containers. On AWS, that host is either an EC2 instance I look after, or Fargate, where AWS looks after it."

---

## Common misunderstandings

| Wrong idea | What really happens |
|:---|:---|
| "Microservices are always better." | They suit big applications and several teams. A small application is simpler as a monolith. |
| "Microservices make the AWS bill smaller." | Only if quiet services are scaled down. Many small services each have a minimum cost. |
| "An image and a container are the same thing." | An image is the stored package. A container is a running copy made from it. |
| "Pushing an image to Amazon ECR starts my application." | Amazon ECR only stores the image. Something must pull it and run it. |
| "A container has its own operating system kernel." | It shares the host's kernel. A virtual machine has its own. |
| "Containers are as strongly separated as VMs." | They share a kernel, so the separation is weaker. Fargate gives each task its own kernel. |

---

## Lessons in this section

| Lesson | Topic | What it covers |
|:---:|:---|:---|
| 1 to 3 | Course introduction | Notes not written yet. |
| 4 | [Intro to Microservices](04-intro-to-microservices.md) | Monoliths, microservices, and deployment strategies. |
| 5 | [Intro to Containers](05-intro-to-containers.md) | Images, containers, registries, and containers versus virtual machines. |

---

| Previous | Course | Lessons |
|:---|:---:|---:|
| Start of course | [Course index](../README.md) | [First lesson: Intro to Microservices →](04-intro-to-microservices.md) |
