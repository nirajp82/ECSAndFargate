# Section 1 — Introduction: summary

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 1:** Introduction &nbsp;·&nbsp; **Covers:** Lessons 4 and 5

| Previous | Course | Lessons |
|:---|:---:|---:|
| Start of course | [Course index](../README.md) | [First lesson: Intro to Microservices →](04-intro-to-microservices.md) |

This page explains Section 1 in plain words, one goal at a time. Each goal starts with a short answer, then a picture, then the steps. The lessons linked at the end of each goal have the full detail.

---

**Goals**

After this section, you should be able to:

1. [Explain the difference between a monolith and microservices, and when to use each.](#goal-1-monolith-or-microservices)
2. [Explain how a new version of a service can replace the old one safely.](#goal-2-releasing-a-new-version-safely)
3. [Explain what a container is, and the pieces around it.](#goal-3-what-a-container-is)
4. [Explain how a container differs from a virtual machine.](#goal-4-container-or-virtual-machine)
5. [Explain how your code becomes a running container.](#goal-5-from-code-to-running-container)

Also on this page: [The whole journey in one story](#the-whole-journey-in-one-story), [Common mix-ups](#common-mix-ups), [Lessons in this section](#lessons-in-this-section).

---

### Goal 1: Monolith or microservices

**Short answer:** A **monolith** is an app built as one big program. **Microservices** split the same app into small programs, each doing one job. The small programs talk to each other over the network.

Think of a restaurant kitchen. In a monolith, one cook does everything. With microservices, one cook does grills, another salads, another desserts. If the dessert cook is off sick, you can still order a steak.

![A monolith with users, threads, and posts in one Node.js API service, split into three separate microservices](../images/04-monolith-vs-microservices.png)

#### What changes when you split the app

| | Monolith | Microservices |
|:---|:---|:---|
| A bug in one part | Can bring down the whole app | Stops only that one feature |
| More traffic | Copy the whole app | Add copies of only the busy part |
| A small change | Rebuild and release everything | Release only that one service |

#### What it costs you

1. Calls between services go over the network, so they are slower and can fail.
2. Finding a bug is harder, because one request can pass through many services.
3. You have many more programs to deploy, watch, and secure.
4. Each service should keep its own data, not share one database.

#### Which to choose

| Choice | Use it when | Example |
|:---|:---|:---|
| Monolith | The app and team are small, or the product is still changing | A three-person startup building its first version |
| Microservices | Parts must grow, change, or fail on their own, and several teams work on the app | An online shop where search gets ten times more traffic than checkout |

#### Say it in your own words

"A monolith is one big program. Microservices split it into small programs, each with one job, that talk over the network. That lets each part fail, grow, and change on its own, but it costs network calls and more programs to run. I start with a monolith, and split parts out when they clearly need it."

Full lesson: [Lesson 4](04-intro-to-microservices.md).

---

### Goal 2: Releasing a new version safely

**Short answer:** When you release a new version of a service, you do not switch everyone over at once and hope. A **load balancer** moves customers from the old version to the new one in a planned way. The plan is called a **deployment strategy**.

Think of moving a shop to a new building. You can move one shelf at a time, open the new shop and switch the sign in one go, or let a few customers try the new shop first.

#### The four ways to switch

| Strategy | How customers move to the new version | Use it when |
|:---|:---|:---|
| Rolling update | Old copies are swapped for new ones a few at a time | You want the simplest release |
| Blue/green | A full new copy runs next to the old one, then everyone moves at once | You need a clean switch and a fast way back |
| Canary | A small share, such as 10%, moves first, then the rest | A few real users should try it first |
| Linear | Equal shares move at fixed times, such as 10% every few minutes | You want a slow, steady move |

Amazon ECS supports all four.

#### Say it in your own words

"A deployment strategy is the plan for moving customers from the old version to the new one. A rolling update swaps copies a few at a time. Blue/green switches everyone at once to a full new copy. Canary and linear move a small share first, so problems show up early."

Full lesson: [Lesson 4](04-intro-to-microservices.md).

---

### Goal 3: What a container is

**Short answer:** A **container** is your app packed together with everything it needs to run: its runtime, libraries, and settings. Because it carries everything with it, it runs the same on your laptop, a test server, or AWS.

Think of a packed lunchbox. Everything for the meal is inside, so it does not matter whose table you eat it at.

#### The pieces around a container

| Piece | What it is, in plain words | Everyday comparison |
|:---|:---|:---|
| Image | The saved template a container starts from | A cake mould |
| Container | A running copy made from the image | A cake made from the mould |
| Container engine | The program that builds images and runs containers, such as Docker | The kitchen |
| Container host | The computer that runs the containers | The table |
| Registry | An online store of images, such as Docker Hub or Amazon ECR | The warehouse |

**Important:** One image can make many identical containers, just as one mould makes many cakes.

#### Say it in your own words

"A container is my app plus everything it needs, packed together, so it runs the same everywhere. It starts from an image, which is kept in a registry such as Amazon ECR. A container engine such as Docker runs it on a container host."

Full lesson: [Lesson 5](05-intro-to-containers.md).

---

### Goal 4: Container or virtual machine

**Short answer:** A **virtual machine (VM)** is a whole pretend computer, with its own full operating system. A **container** shares the operating system's core (the *kernel*) with the computer it runs on. So a container is much smaller, and starts in seconds instead of minutes.

Think of housing. Each VM is a separate house, with its own walls, plumbing, and power. Containers are flats in one building: each flat is private, but they share the building's plumbing and power.

| Containers on one host | Virtual machines on one host |
|:---|:---|
| ![Six apps run as containers on Docker, on one host operating system, on the infrastructure](../images/05-docker-containers.png) | ![Three virtual machines, each with its own guest operating system and app, run on a hypervisor on the infrastructure](../images/05-docker-virtual-machines.png) |

*Source: Docker documentation.*

Look at the two pictures. On the left, all six apps share one **Host Operating System**. On the right, every app carries its own **Guest Operating System**. That extra operating system is what makes a VM heavier.

#### Side by side

| | Virtual machine | Container |
|:---|:---|:---|
| Size | Gigabytes | Megabytes |
| Start time | Minutes | Seconds |
| Separation | Strong: its own kernel | Weaker: shares the host's kernel |
| Use it when | You need strong separation, or a different operating system | You want small, fast packages for each microservice |

#### Say it in your own words

"A virtual machine is a whole computer with its own operating system. A container shares the host's kernel, so it is far smaller and starts in seconds. I use containers for microservices, and a VM when I need strong separation or a different operating system."

Full lesson: [Lesson 5](05-intro-to-containers.md).

---

### Goal 5: From code to running container

**Short answer:** You write your code and a **Dockerfile**, a short recipe that lists what the app needs. Docker turns the recipe into an **image**. You store the image in a **registry**. Any computer can then download it and run it as a container.

#### Step by step

1. You write the app's code, and a Dockerfile that says how to package it.
2. Docker builds an image from the Dockerfile: `docker build -t python-app -f Dockerfile app`.
3. You upload the image to a registry, such as Amazon ECR: `docker push`.
4. A container host downloads the image: `docker pull`.
5. The host starts as many containers from it as you need: `docker run`.

#### How this looks on AWS

| Idea | ECS on EC2 | ECS on Fargate |
|:---|:---|:---|
| Where images are stored | Amazon ECR | Amazon ECR |
| The container host | An EC2 instance that you look after | A computer that AWS looks after, which you never see |
| Use it when | You need control of the host, such as GPUs | You do not want to look after any servers |

**Warning:** The Amazon Linux 2 version of the ECS-optimized AMI reached end of life on June 30, 2026. Use the Amazon Linux 2023 version for new EC2 container hosts.

#### Say it in your own words

"I write a Dockerfile, and Docker builds an image from it. I push the image to a registry such as Amazon ECR. A container host pulls the image and runs it as containers. On AWS, that host is either an EC2 instance I look after, or Fargate, where AWS looks after it."

Full lesson: [Lesson 5](05-intro-to-containers.md). Docker commands in detail: [my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/04_DockerImage/04_03_Docker_CreateImage.md).

---

### The whole journey in one story

1. Your online shop is one big program, a **monolith**. A bug in recommendations keeps crashing checkout.
2. You split recommendations out into its own small program, a **microservice**.
3. You pack the new service and everything it needs into a **container image**, using a Dockerfile.
4. You push the image to **Amazon ECR**.
5. On AWS, a container host pulls the image and runs it as **containers**.
6. Containers share the host's kernel, so many of them fit on one host. That is much lighter than one **virtual machine** per service.
7. When you release version 2, a **deployment strategy** moves customers over safely, for example a few copies at a time.

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "Microservices are always better." | They suit big apps and several teams. A small app is simpler as a monolith. |
| "Microservices make the AWS bill smaller." | Only if quiet services are scaled down. Many small services each have a minimum cost. |
| "An image and a container are the same thing." | An image is the saved template. A container is a running copy made from it. |
| "A container has its own operating system kernel." | It shares the host's kernel. A virtual machine has its own. |
| "Containers are as strongly separated as VMs." | They share a kernel, so the separation is weaker. Fargate gives each task its own kernel. |

---

### Lessons in this section

| # | Lesson | Goals it covers |
|:---:|:---|:---|
| 1 to 3 | (notes not written yet) | |
| 4 | [Intro to Microservices](04-intro-to-microservices.md) | 1, 2 |
| 5 | [Intro to Containers](05-intro-to-containers.md) | 3, 4, 5 |

---

| Previous | Course | Lessons |
|:---|:---:|---:|
| Start of course | [Course index](../README.md) | [First lesson: Intro to Microservices →](04-intro-to-microservices.md) |
