# Lesson 5 — Intro to Containers

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 1:** Introduction &nbsp;·&nbsp; **Completed:** November 27, 2026

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 4: Intro to Microservices](04-intro-to-microservices.md) | [Course index](../README.md) | [Lesson 6: Intro to ECS →](../02-ecs/06-intro-to-ecs.md) |

---

**On this page**

| Section | What it covers |
|:---|:---|
| [Revision summary](#revision-summary) | The whole lesson on one screen |
| [Words to know](#words-to-know) | Every term, in plain words |
| [1. The problem: software breaks when it moves](#1-the-problem-software-breaks-when-it-moves) | Why "it works on my laptop" is not enough |
| [2. What a container holds](#2-what-a-container-holds) | The application and everything it needs |
| [3. Containers versus virtual machines](#3-containers-versus-virtual-machines) | Why containers are lighter |
| [4. The container host](#4-the-container-host) | The machine that runs the containers |
| [5. From source code to running container](#5-from-source-code-to-running-container) | Source code, engine, image, registry |
| [6. How this maps to ECS and Fargate](#6-how-this-maps-to-ecs-and-fargate) | The AWS name for each piece |
| [Common mix-ups](#common-mix-ups) | Wrong ideas beginners often have |
| [Test yourself](#test-yourself) | Four quiz questions |
| [Practical notes](#practical-notes) | Real-world advice |
| [My notes / practice](#my-notes--practice) | Hands-on tasks |
| [FAQ](#faq) | Questions and answers |

---

### Revision summary

```mermaid
flowchart LR
    subgraph APP["Your application"]
        MS["Microservice<br/>small program, one job"]
    end
    subgraph PKG["Packaging"]
        CT["Container<br/>the program plus<br/>everything it needs"]
    end
    subgraph AWS["AWS"]
        ECR["Amazon ECR<br/>stores the images"]
        ECS["Amazon ECS and Fargate<br/>run the containers"]
    end
    MS -->|"packed into a"| CT -->|"image pushed to"| ECR --> ECS
    classDef past fill:#3d444d,stroke:#8b949e,color:#ffffff
    classDef now fill:#1f6feb,stroke:#58a6ff,color:#ffffff
    class MS,ECR,ECS past
    class CT now
```

**Why it matters:** An app that works on a laptop often fails on a server with different software. A container carries everything the app needs, so it runs the same everywhere.

#### Containers and the pieces around them

A container is a package that holds an application with everything it needs to run, isolated from other containers. It runs on a container host and starts from an image stored in a registry.

| Piece | What it is | Everyday comparison |
|:---|:---|:---|
| Container | The app plus its runtime, libraries, and configuration files, running on its own | A packed lunchbox |
| Image | The read-only template a container starts from | A cake mould |
| Container engine | The software that builds images and runs containers, such as Docker | The factory |
| Container host | The machine with one operating system and a container engine that runs many containers | The table the lunchboxes sit on |
| Registry | A store of images that hosts download from, such as Docker Hub or Amazon ECR | The warehouse |

A container has no kernel of its own; it uses the host's kernel. Most images still include an operating system's files, such as Ubuntu's tools.

#### Containers versus virtual machines

A virtual machine (VM) is a whole simulated computer with its own operating system. A container shares the host's one kernel, so it is much smaller and faster.

| | Virtual machine | Container |
|:---|:---|:---|
| Runs on | A hypervisor, such as VMware ESXi or Hyper-V | A container engine, such as Docker |
| Operating system | Each VM has its own, with its own kernel | All containers share the host's kernel |
| Size and start time | Gigabytes; starts in minutes | Megabytes; starts in seconds |
| Isolation | Strong: separate kernels | Weaker: a shared kernel |
| Files | Its own disk | Shares the image's read-only files, plus a thin writable layer that is deleted with the container |
| Use it when | You need strong isolation or a different operating system. | You want small, fast, dense packaging for each microservice. |

#### From source code to running container

1. The developer writes the source code and lists its dependencies in a Dockerfile.
2. The container engine builds an image: `docker build -t python-app -f Dockerfile app`.
3. The developer pushes the image to a registry with `docker push`.
4. A container host pulls the image with `docker pull` and starts as many containers as needed with `docker run`.

#### How this maps to AWS

| Idea | ECS on EC2 | ECS on Fargate |
|:---|:---|:---|
| Registry | Amazon Elastic Container Registry (ECR) | Amazon ECR |
| Container host | An EC2 instance you manage, usually from the Amazon ECS-optimized AMI | Managed by AWS; you never see it |
| Kernel | Shared by all containers on the instance | Each task gets its own kernel |
| Use it when | You need control of the host, such as GPUs or a special instance type. | You do not want to manage any servers. |

**Warning:** The Amazon Linux 2 ECS-optimized AMI reached end of life on June 30, 2026. Use the Amazon Linux 2023 version for new EC2 container hosts.

#### When to use a container or a VM

| Choice | Use it when | Example |
|:---|:---|:---|
| A container | The app should start fast, pack densely onto servers, and run the same everywhere. | A .NET web API that runs as five copies. |
| A virtual machine | The app needs its own operating system or kernel, or strong isolation. | An old Windows app that needs a full desktop. |

#### Key takeaways

- **A developer says "it works on my laptop" but it fails on the test server:** Package the app as a container image. The same files and runtime then run everywhere.
- **A manager asks why the team should move from one VM per service to containers:** Each VM carries a whole operating system. Containers share one kernel, so more services fit on the same hardware and start in seconds.
- **A security reviewer worries that containers share a kernel:** That is true on one EC2 instance, so keep its AMI patched. Fargate gives each task its own kernel.

---

### Words to know

| Term | Plain meaning |
|:---|:---|
| Environment | One place where software runs, such as a developer's laptop, a test server, or production. |
| Production | The environment that real users use. |
| Staging | A copy of production used for a final check before release. |
| Dependency | Something the application needs to run, such as Python 3 or a specific library. |
| Library | Ready-made code the application uses, such as a library for reading JSON. |
| Binary | A ready-to-run program file. "Other binaries" means other programs the application calls. |
| Runtime | The software that runs the code, such as the Python interpreter or the .NET runtime. |
| Container | A running package that holds an application and everything it needs, isolated from other containers. |
| Virtual machine (VM) | A full computer, including its own operating system, simulated in software on a real server. |
| Hypervisor | The software that runs VMs on a physical server. VMware ESXi and Microsoft Hyper-V are examples. |
| Kernel | The core of an operating system. It talks to the hardware and shares memory and CPU between programs. |
| Container engine | Software that builds images and starts, stops, and removes containers. Docker is one. It is also called the container runtime. |
| Container host | The machine, physical or virtual, that runs the container engine and the containers. |
| Image (container image) | A read-only template that holds the application and its dependencies. Containers start from it. |
| Registry (container registry) | A store of images. Developers push images in, and hosts pull images out. Docker Hub is a public one. |
| Amazon ECR (Elastic Container Registry) | AWS's managed container registry. |
| Writable layer | A thin, private storage layer Docker adds on top of the image for each container. It is deleted with the container. |
| Volume | Storage that lives outside the container, so its data survives when the container is deleted. |
| Amazon EC2 instance | A virtual server that you rent in AWS. |
| AMI (Amazon Machine Image) | A saved disk image that AWS uses to start an EC2 instance, including its operating system. |
| AWS Fargate | A way to run ECS containers where AWS manages the container hosts for you. |
| Task | ECS's word for one or more containers that run together. |

---

### 1. The problem: software breaks when it moves

Software moves from a developer's laptop to test, staging, and production, and each place can have different software installed. A difference in any of them can make the application fail, which is the problem containers solve.

#### The running example

My Docker sample app `Python_App` is a tiny Python program that prints a greeting. This lesson follows it from source code to a running container:

```text
C:\Projects\Personal\Docker\BuildDockerImage\Python_App\
├── Dockerfile        <- the build instructions, written by the developer, read by Docker
└── app\
    └── app.py        <- the source code: print("Pranam from python app!")
```

#### What goes wrong

| Difference between environments | Example |
|:---|:---|
| Software dependencies | The laptop has Python 3.12, but the test server has Python 3.10. A feature the code uses does not exist in 3.10. |
| Security policies | Staging blocks writing to a folder the app writes to on the laptop. |
| Network environment | Production uses a different DNS server (the service that turns names into network addresses), so the app cannot find the database. |

Without containers, the developer waits for the operations team to install the right versions on each server. If two apps on one server need different Python versions, the team must keep both working. That slows every release.

#### The shipping container idea

A shipping container is a standard steel box. A crane lifts it from a ship onto a train or a truck, and nobody opens it on the way. A software container works the same way: you pack the app once, and any machine with a container engine runs it unchanged.

> **Remember this:** A container packs the app with everything it needs, so it runs the same everywhere.

---

### 2. What a container holds

A container holds your application plus the runtime, libraries, configuration files, and other programs it needs. It does not hold a kernel: it borrows the kernel of the host it runs on.

| Item | What it is | In the Python app |
|:---|:---|:---|
| Application | The code you wrote. | `app.py` |
| Runtime | The software that runs the code. | Python 3 |
| Libraries | Ready-made code the app uses. | None here. A real app might use `requests` for HTTP calls. |
| Configuration files | Settings that control how the app runs. | None here. A real app might have `config.json`. |
| Other binaries | Other programs the app needs. | The Ubuntu tools that come with the base image. |

The developer lists the contents in a Dockerfile. Here is the `Python_App` Dockerfile:

```dockerfile
# Start from the Ubuntu image: this brings Ubuntu's files and tools, but not a kernel
FROM ubuntu
# Install the runtime (Python 3) inside the image
RUN apt-get update && apt-get install -y python3
# Copy the source code from the build folder into /app inside the image
COPY . /app
# The command that runs when a container starts
CMD ["python3", "/app/app.py"]
```

[Dockerfiles in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/04_DockerImage/04_02_DockerFile.md) explain each instruction.

Because there is no kernel inside, a container starts in seconds: there is no operating system to boot, only a program to start. The image still carries Ubuntu's *files*, such as its package manager and shell.

> **Remember this:** A container brings its own files, but borrows the host's kernel.

---

### 3. Containers versus virtual machines

A virtual machine is a complete computer simulated in software, with its own operating system and kernel. Containers skip that layer and share the host's kernel. [Docker versus VMs in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/01_01_DockerOverview.md) has the full comparison.

```mermaid
flowchart LR
    subgraph VMS["On VMs: four full operating systems"]
        direction TB
        V1["App 1 + Full OS"]
        V2["App 2 + Full OS"]
        V3["App 3 + Full OS"]
        V4["App 4 + Full OS"]
        HV["Hypervisor<br/>(VMware ESXi or Hyper-V)"]
        V1 & V2 & V3 & V4 --> HV
    end
    subgraph CTS["In containers: one shared kernel"]
        direction TB
        C1["App 1"]
        C2["App 2"]
        C3["App 3"]
        C4["App 4"]
        ENG["Container engine (Docker)"]
        OS["One operating system and kernel"]
        C1 & C2 & C3 & C4 --> ENG --> OS
    end
    classDef os fill:#cf222e,stroke:#ff7b72,color:#ffffff
    classDef ct fill:#1a7f37,stroke:#3fb950,color:#ffffff
    classDef base fill:#1f6feb,stroke:#58a6ff,color:#ffffff
    class V1,V2,V3,V4 os
    class C1,C2,C3,C4 ct
    class HV,ENG,OS base
```

Four VMs spend four operating systems' worth of memory, CPU, and disk before any app runs. Four containers share one kernel and add only their own files.

#### What is shared and what is not

Containers started from the same image share two things: the host's **kernel**, and the image's **read-only files**. On top, each container gets its own thin *writable layer*. When the app writes a file, the file goes into that layer, and other containers cannot see it. Deleting the container deletes its writable layer, and the image stays unchanged ([Docker docs: Storage drivers](https://docs.docker.com/engine/storage/drivers/)).

Think of a printed worksheet under tracing paper. Three students share the worksheet, but each writes on their own tracing paper.

Containers and VMs often work together. On AWS, containers usually run inside VMs: EC2 instances for ECS on EC2, or isolated virtual environments that AWS manages for Fargate.

> **Remember this:** VMs each carry a whole OS. Containers share one kernel and add only a thin layer each.

---

### 4. The container host

A container host is the machine, physical or virtual, that runs your containers. It needs a compatible operating system and a container engine, such as Docker, installed on it.

- **Compatible operating system:** Linux containers need a Linux kernel. Windows containers need a Windows host.
- **One standard:** your team should pick one operating system for its container hosts and set them all up the same way.
- **Example:** VMware's Photon OS is a small Linux built to be a container host on VMware ([Photon OS](https://vmware.github.io/photon/)). On AWS, you use the Amazon ECS-optimized AMI instead (section 6).

---

### 5. From source code to running container

Getting from source code to a running container takes five pieces: the code, its dependencies, a container engine, an image, and a registry. The engine builds the image once, the registry stores it, and any host can then run it.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Eng as Container engine (Docker)
    participant Reg as Registry (Docker Hub or ECR)
    participant Host as Container host
    Dev->>Eng: docker build (source code + Dockerfile)
    Eng-->>Dev: Image python-app is ready
    Dev->>Reg: docker push the image
    Host->>Reg: docker pull the image
    Host->>Host: docker run: start one or more containers
```

1. **The developer writes the source code**, `app.py`, on their laptop.
2. **The developer defines the dependencies** in the `Dockerfile`: start from Ubuntu, install Python 3, copy the code in.
3. **The container engine builds the image.** In the `Python_App` folder, the developer runs:

   ```powershell
   # build: create an image from a Dockerfile
   # -t python-app: name (tag) the image "python-app"
   # -f Dockerfile: use this Dockerfile
   # app: the build folder; COPY . /app copies its files, so app.py lands at /app/app.py
   docker build -t python-app -f Dockerfile app
   ```

4. **The developer pushes the image to a registry** with `docker push`, so other machines can download it. [Publishing an image in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/04_DockerImage/04_01_Introduction.md) shows the Docker Hub steps. Pushing to Amazon ECR is in a later lesson.
5. **A container host runs containers from the image.** One image can start many identical containers.

   ```powershell
   # run: start a container from the image; --rm deletes the container when it exits
   docker run --rm python-app
   ```

   Output:

   ```text
   Pranam from python app!
   ```

An image is like a cake mould, and a container is a cake made from it. You make the mould once and bake as many cakes as you need.

> **Remember this:** Build the image once, store it in a registry, run it as many containers as you need.

---

### 6. How this maps to ECS and Fargate

On AWS, each general piece has an AWS service behind it. Amazon ECR is the registry, EC2 instances or Fargate are the container hosts, and Amazon ECS decides which containers run where.

```mermaid
flowchart LR
    subgraph LAPTOP["Your laptop"]
        CODE["Source code + Dockerfile"] --> IMG["Image built by Docker"]
    end
    subgraph AWS["AWS account, one region"]
        ECR["Amazon ECR<br/>registry"]
        subgraph VPC["Your VPC"]
            HOST["Container host<br/>EC2 instance or Fargate"]
        end
        ECS["Amazon ECS<br/>decides what runs where"]
    end
    IMG -->|"docker push"| ECR
    ECS -->|"tells host to run"| HOST
    HOST -->|"pulls image"| ECR
```

| | ECS on EC2 | ECS on Fargate |
|:---|:---|:---|
| Who runs the container host | You. You launch EC2 instances, patch them, and scale them. | AWS. You never see the host. |
| Container host OS | You choose an AMI, usually the Amazon ECS-optimized AMI, which comes ready with Docker and the ECS agent ([ECS-optimized AMI docs](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs-optimized_AMI.html)). | AWS chooses. Fargate supports Linux and Windows containers. |
| Kernel sharing | Containers on one EC2 instance share its kernel. | "Each Fargate task has its own isolation boundary and does not share the underlying kernel" ([Fargate docs](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html)). |
| Use it when | You need control of the host, such as GPUs, a specific instance type, or the lowest cost at steady high load. | You want no servers to manage, or each task needs strong isolation. |

A *task* is ECS's word for one or more containers running together. Later lessons cover tasks.

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "A container has no operating system at all." | It has no kernel of its own. It usually still includes an OS's files, such as Ubuntu's tools from `FROM ubuntu`. |
| "Containers and VMs are the same thing." | A VM carries a full OS with its own kernel. A container shares the host's kernel. |
| "An image and a container are the same." | An image is the read-only template. A container is one running copy made from it. |
| "A file my app writes inside a container is saved forever." | It goes into the container's writable layer, which is deleted with the container. Use a volume or a database to keep data. |
| "A Linux container can run on any host." | It needs a Linux kernel. Docker Desktop on Windows runs a small Linux VM to provide one. |
| "Containers replace VMs everywhere." | On AWS, your containers usually run inside VMs: EC2 instances, or isolated virtual environments that AWS manages for Fargate. |

---

### Test yourself

<details>
<summary>1. Why does a container start in seconds while a VM takes minutes?</summary>

A VM must boot a whole operating system. A container uses the host's kernel, which is already running, so only the application needs to start.
</details>

<details>
<summary>2. Three containers start from the same image. One container writes a log file. Can the other two see the log file?</summary>

No. The file goes into that container's own writable layer. The image files underneath are shared and read-only.
</details>

<details>
<summary>3. Put these in order: push to registry, write source code, run containers, build image, define dependencies.</summary>

Write source code, define dependencies, build image, push to registry, run containers.
</details>

<details>
<summary>4. With ECS on Fargate, who manages the container host, and do tasks share a kernel?</summary>

AWS manages the container host. Each Fargate task has its own isolation boundary and does not share the kernel with other tasks.
</details>

---

### Practical notes

#### Image size and speed

- Smaller images download faster, so containers start sooner. `FROM ubuntu` is large. Slim images such as `python:3.12-slim` are much smaller.
- On AWS, a fresh host pulls the image from ECR before it starts a container. Large images slow down scaling.

#### Data

- The writable layer disappears with the container. Store anything you need to keep in a database, a volume, or Amazon S3.
- ECS replaces failed containers with new ones, so never rely on files written inside a container.

#### Security and cost

- Containers on one host share its kernel, so a kernel flaw could affect them all. On ECS on EC2, keep the host AMI patched.
- Containers pack many services onto one host, which uses hardware better than one VM per service.
- Amazon ECR charges for stored image data, so delete old images you no longer need.

---

## My notes / practice

These tasks run only on your own computer with Docker Desktop. They do not use AWS and cost nothing.

- [ ] **Build the Python app image.** In PowerShell:

  ```powershell
  # Go to the sample app (I only read and build it, I do not edit it)
  cd C:\Projects\Personal\Docker\BuildDockerImage\Python_App
  # Build an image named python-app; the "app" folder is the build folder
  docker build -t python-app -f Dockerfile app
  # Run it once; --rm removes the container when the program ends
  docker run --rm python-app
  ```

  Expected output: `Pranam from python app!`
- [ ] **Check the image size.** Compare your image with the Ubuntu image it starts from:

  ```powershell
  # image ls: list local images; note the SIZE column
  docker image ls python-app
  # pull: download the plain Ubuntu image, so it is listed locally for comparison
  docker pull ubuntu
  docker image ls ubuntu
  ```

- [ ] **See the writable layer.** Write a file in one container, then check that a new container does not have it:

  ```powershell
  # -d: run in the background; --name: give it a name; sleep keeps it alive for 10 minutes
  docker run -d --name test1 python-app sleep 600
  # exec: run a command inside the running container; this writes a file into its writable layer
  docker exec test1 sh -c "echo hello > /tmp/note.txt"
  # ps -s: list containers with SIZE, which shows the writable layer's size
  docker ps -s
  # A new container from the same image does not have the file: this prints an error
  docker run --rm python-app cat /tmp/note.txt
  ```

- [ ] **Clean up.** Remove the container and both images:

  ```powershell
  # rm -f: stop and delete the test container, including its writable layer
  docker rm -f test1
  # image rm: delete the python-app image and the Ubuntu image from your laptop
  docker image rm python-app ubuntu
  ```

---

## FAQ

**Q1. What problem do containers solve?**
Software often breaks when it moves between environments, because each one has different software versions, security rules, or network settings. A container carries the app with everything it needs, so it runs the same everywhere.

**Q2. What is a "container"?**
A container is a running package that holds an application with its runtime, libraries, and configuration files. It is isolated from other containers on the same machine.

**Q3. Why are containers called "containers"?**
The name comes from shipping containers, which move between ships, trains, and trucks without being opened. A software container moves between machines without its contents changing.

**Q4. What is the difference between a container and a virtual machine?**
A virtual machine runs a full operating system with its own kernel. A container shares the host's kernel, so it is smaller and starts much faster.

**Q5. Does a container have its own operating system?**
A container has no kernel of its own and uses the host's kernel. However, most images include an operating system's files, such as Ubuntu's tools.

**Q6. What is a "container engine"?**
A container engine is the software that builds images and starts and stops containers. Docker is the most common one.

**Q7. What is a "container host"?**
A container host is the physical server or VM that runs the container engine and the containers. It needs an operating system that is compatible with the containers, such as Linux for Linux containers.

**Q8. What is the difference between an image and a container?**
An image is a read-only template built once. A container is one running copy made from that image, and one image can start many containers.

**Q9. What is a "container registry"?**
A container registry is a store of images. Developers push images into it, and container hosts pull images from it. Docker Hub and Amazon ECR are examples.

**Q10. What happens to files an app writes inside a container when the container is deleted?**
They are deleted too, because they live in that container's own writable layer. Data you need to keep belongs in a database, a volume, or storage such as Amazon S3.

**Q11. (Real world) A developer says, "It works on my laptop, but it fails on the test server." How do you answer?**
Suggest packaging the app as a container image. The test server then runs the exact same files, runtime, and libraries as the laptop, which removes most environment differences.

**Q12. (Real world) Your manager asks why the team should move from one VM per service to containers. How do you answer?**
Each VM carries a whole operating system, which wastes memory, CPU, and disk. Containers share one kernel, so many more services fit on the same hardware and they start in seconds.

**Q13. (Real world) A security reviewer says containers are unsafe because they share a kernel. How do you answer on AWS?**
On ECS with EC2, containers on one instance do share its kernel, so keep the AMI patched. On ECS with Fargate, each task has its own isolation boundary and does not share a kernel with other tasks.

---

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 4: Intro to Microservices](04-intro-to-microservices.md) | [Course index](../README.md) | [Lesson 6: Intro to ECS →](../02-ecs/06-intro-to-ecs.md) |
