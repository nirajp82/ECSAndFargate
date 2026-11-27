# Lesson 5 — Intro to Containers

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 1:** Introduction &nbsp;·&nbsp; **Completed:** November 27, 2026

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 4: Intro to Microservices](04-intro-to-microservices.md) | [Course index](../README.md) | Lesson 6 (notes not written yet) |

---

**Warning:** The video says containers share "parts of the OS that are read only" and each container "has its own mount" for writes. That is close but blurs two things. The containers share the host's **kernel**, which is the core of the operating system. Separately, containers started from the same **image** share that image's read-only files. Docker then adds "a new writable layer on top of the underlying layers" for each container. That layer is deleted when the container is deleted ([Docker docs: Storage drivers](https://docs.docker.com/engine/storage/drivers/)). Section 3 explains both.

**Warning:** The video says "each container doesn't need an operating system." A container has no operating system kernel of its own. However, most images still include an operating system's files and tools. For example, my `Python_App` image starts `FROM ubuntu`, so it carries Ubuntu's files. Section 2 shows this.

---

**On this page**

| Section | What it covers |
|:---|:---|
| [Revision summary](#revision-summary) | The whole lesson on one screen |
| [Words to know](#words-to-know) | Every term, in plain words |
| [The big picture](#the-big-picture) | The parts of the lesson and the running example |
| [1. The problem: software breaks when it moves](#1-the-problem-software-breaks-when-it-moves) | Why "it works on my laptop" is not enough |
| [2. What a container holds](#2-what-a-container-holds) | The application and everything it needs |
| [3. Containers versus virtual machines](#3-containers-versus-virtual-machines) | Why containers are lighter |
| [4. The container host](#4-the-container-host) | The machine that runs the containers |
| [5. From source code to running container](#5-from-source-code-to-running-container) | Source code, engine, image, registry |
| [6. How this maps to ECS and Fargate](#6-how-this-maps-to-ecs-and-fargate) | The AWS name for each piece |
| [Common mix-ups](#common-mix-ups) | Wrong ideas beginners often have |
| [Test yourself](#test-yourself) | Four quiz questions |
| [Practical notes](#practical-notes) | Real-world advice |
| [Recap](#recap) | One line per idea |
| [My notes / practice](#my-notes--practice) | Hands-on tasks |
| [FAQ](#faq) | Questions and answers |

---

### Revision summary

```mermaid
flowchart LR
    subgraph L4["Lesson 4"]
        MS["Microservices<br/>small programs, one job each"]
    end
    subgraph L5["This lesson"]
        CT["Containers<br/>package each microservice<br/>with everything it needs"]
    end
    subgraph LATER["Later lessons"]
        ECS["Amazon ECS and Fargate<br/>run the containers on AWS"]
    end
    MS -->|"each one runs in a"| CT --> ECS
    classDef past fill:#3d444d,stroke:#8b949e,color:#ffffff
    classDef now fill:#1f6feb,stroke:#58a6ff,color:#ffffff
    class MS,ECS past
    class CT now
```

**Purpose of this lesson:**

1. You want to run microservices on AWS with Amazon ECS and Fargate.
2. Each microservice must run the same way on a laptop, in testing, and in production.
3. Running each one in its own virtual machine works, but wastes a lot of memory, CPU, and disk.
4. This lesson teaches *containers*, a lighter way to package each microservice so it runs the same everywhere.

**The main ideas:**

- **A container** is a package holding an application plus everything it needs: libraries, configuration files, and runtime.
- **A virtual machine** holds a complete operating system for every application.
- **A container host** is the machine with one operating system and a container engine that runs many containers.
- **An image** is the read-only template a container starts from.
- **A registry** is a store of images that hosts download from.

#### The problem containers solve

Software moves from a developer's laptop to a test environment, then staging, then production. Each place can differ in installed software versions, security policies, and network settings. Any difference can make the application fail. A container carries the application together with everything it needs, so these differences no longer matter. The name comes from shipping containers, which move between ships, trains, and trucks without anyone touching what is inside.

#### What a container holds

A container holds the application code, its dependencies, its libraries, its configuration files, and the runtime it needs, such as a specific Python version. A container has no kernel of its own. It uses the host's kernel. Most images still include an operating system's files, such as Ubuntu's tools.

#### Containers versus virtual machines

- **A virtual machine** runs on a hypervisor, such as VMware ESXi or Hyper-V. Each VM has its own full operating system. Four VMs means four operating systems using memory, CPU, and disk.
- **A container** runs on a container engine, such as Docker, on one shared operating system. Four containers share one kernel. They are smaller, use less memory and CPU, and start in seconds.
- Containers share the kernel, so their isolation is weaker than a VM's. VMs are the better choice when you need strong isolation or a different operating system.
- Containers started from the same image share the image's read-only files. Each container gets its own thin writable layer, which is deleted with the container.

#### The container host

A container host is the machine that runs containers. It can be a physical server or a VM. It needs a compatible operating system and a container engine. Linux containers need a Linux host, and Windows containers need a Windows host. VMware's Photon OS is a small Linux built to be a container host.

#### From source code to running container

1. The developer writes the source code.
2. The developer lists the dependencies: the libraries, runtime, and operating system the code needs.
3. The container engine builds an image from the code and dependencies. An image is a template.
4. The developer pushes the image to a registry, such as Docker Hub or Amazon ECR.
5. A container host pulls the image and starts as many containers from it as needed.

With Docker, the build command is `docker build -t python-app -f Dockerfile app`. The `-t` flag names the image, `-f` picks the Dockerfile, and the last word is the build folder. The run command is `docker run --rm python-app`, where `--rm` deletes the container when it exits. `docker push` uploads an image to a registry, and `docker pull` downloads one.

#### How this maps to AWS

- **The registry** on AWS is Amazon Elastic Container Registry (ECR).
- **The container host**, with ECS on EC2, is an EC2 instance (a virtual server in AWS) that you manage. It is usually built from the Amazon ECS-optimized AMI, a ready-made machine image with Docker and the ECS agent installed.
- **The container host**, with ECS on Fargate, is managed by AWS. You never see it. Each Fargate task (one or more containers that run together) gets its own kernel.
- **Warning:** The Amazon Linux 2 version of the ECS-optimized AMI reached end of life on June 30, 2026. Use the Amazon Linux 2023 version for new EC2 container hosts.

#### When to use each

- **Use a container** for a microservice that should start fast, pack densely onto servers, and run the same everywhere. For example, a .NET web API that runs as five copies.
- **Use a virtual machine** when the application needs its own operating system or kernel, or strong isolation from other workloads. For example, an old Windows application that needs a full desktop environment.
- **Use ECS on EC2** when you need control of the container host, such as a special instance type or GPUs.
- **Use ECS on Fargate** when you do not want to manage any servers.

#### Key takeaways

- **A developer says "it works on my laptop" but it fails in production:** Package the app as a container image. The same files and runtime then run everywhere.
- **A manager asks why not just use VMs:** Each VM carries a whole operating system. Containers share one kernel, so more applications fit on the same hardware, and they start faster.
- **A security reviewer worries that containers share a kernel:** That is true on a shared host. Fargate gives each task its own kernel, and VMs give the strongest isolation.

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
| vSphere | VMware's product for managing ESXi hosts and their VMs. |
| Kernel | The core of an operating system. It talks to the hardware and shares memory and CPU between programs. |
| Container engine | Software that builds images and starts, stops, and removes containers. Docker is one. The course also calls it the container runtime. |
| Container host | The machine, physical or virtual, that runs the container engine and the containers. |
| Container host OS | The operating system on the container host. |
| Image (container image) | A read-only template that holds the application and its dependencies. Containers start from it. |
| Registry (container registry) | A store of images. Developers push images in, and hosts pull images out. |
| Docker Hub | A public registry run by Docker. |
| Amazon ECR (Elastic Container Registry) | AWS's managed container registry. |
| Photon OS | A small Linux operating system from VMware, built to run containers. |
| Writable layer | A thin, private storage layer Docker adds on top of the image for each container. It is deleted with the container. |
| Volume | Storage that lives outside the container, so its data survives when the container is deleted. |
| Amazon EC2 instance | A virtual server that you rent in AWS. |
| AMI (Amazon Machine Image) | A saved disk image that AWS uses to start an EC2 instance, including its operating system. |
| Amazon ECS (Elastic Container Service) | The AWS service that starts, stops, and places containers on container hosts. |
| AWS Fargate | A way to run ECS containers where AWS manages the container hosts for you. |
| Task | ECS's word for one or more containers that run together. |

---

### The big picture

| Part | Plain words |
|:---|:---|
| The problem | Software that works in one place breaks in another. |
| The container | One package with the application and everything it needs. |
| Containers versus VMs | VMs each carry a whole OS. Containers share one. |
| The container host | The machine and OS that run the containers. |
| Build, push, run | Code becomes an image, the image goes to a registry, hosts run containers from it. |

**The running example.** My Docker course's `Python_App` is a tiny Python program. It is one microservice that prints a greeting. This lesson follows it from source code to a running container:

```text
C:\Projects\Personal\Docker\BuildDockerImage\Python_App\
├── Dockerfile        <- the build instructions, written by the developer, read by Docker
└── app\
    └── app.py        <- the source code, written by the developer
```

`app.py` holds one line:

```python
print("Pranam from python app!")
```

---

### 1. The problem: software breaks when it moves

#### The journey of a piece of software

A developer writes the Python app on their laptop. It then moves through several environments:

```mermaid
flowchart LR
    DEV["Developer's laptop<br/>Python 3.12"] --> TEST["Test server<br/>Python 3.10"]
    TEST --> STAGE["Staging<br/>stricter security rules"]
    STAGE --> PROD["Production<br/>VM in a private or public cloud"]
    classDef env fill:#9a6700,stroke:#d29922,color:#ffffff
    class DEV,TEST,STAGE,PROD env
```

Each environment can be a different kind of machine. It might be a physical server, or a VM in the company's own data centre. It might also be a VM in a public cloud such as AWS.

#### What goes wrong

The course names three kinds of difference between environments:

| Difference | Example |
|:---|:---|
| Software dependencies | The laptop has Python 3.12, but the test server has Python 3.10. A feature the code uses does not exist in 3.10. |
| Security policies | Staging blocks writing to a folder the app writes to on the laptop. |
| Network environment | Production uses a different DNS server (the service that turns names into network addresses), so the app cannot find the database by name. |

In the VM world, the developer depends on the operations team to install the right versions on each server. If another application on the same server needs a different version of Python or Java, the team must keep both versions working side by side. Waiting for the operations team and untangling version clashes slows every release.

#### The shipping container idea

A shipping container is a standard steel box. A crane can lift it from a ship onto a train or a truck, and nobody opens it on the way. The goods arrive exactly as they were packed.

A software container works the same way. You pack the application with everything it needs once. Then any machine with a container engine can run it, and the contents arrive unchanged.

> **Remember this:** A container packs the app with everything it needs, so it runs the same everywhere.

---

### 2. What a container holds

#### The contents

| Item | What it is | In the Python app |
|:---|:---|:---|
| Application | The code you wrote. | `app.py` |
| Runtime | The software that runs the code. | Python 3 |
| Libraries | Ready-made code the app uses. | None in this tiny app. A real app might use `requests` for HTTP calls. |
| Configuration files | Settings that control how the app runs. | None here. A real app might have `config.json`. |
| Other binaries | Other programs the app needs. | The Ubuntu tools that come with the base image. |

#### The Dockerfile says what goes in

The developer lists the contents in a Dockerfile. Here is the `Python_App` Dockerfile, with comments:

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

[Dockerfiles in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/04_DockerImage/04_02_DockerFile.md) explain each instruction in detail.

#### What a container does not hold

A container does not hold a kernel. Every container on a host uses the host's kernel. This is why a container starts in seconds: there is no operating system to boot, only a program to start.

The image above still holds Ubuntu's *files*, such as its package manager and shell. So "a container has no operating system" really means "a container has no kernel of its own."

> **Remember this:** A container brings its own files, but borrows the host's kernel.

---

### 3. Containers versus virtual machines

[Docker versus VMs in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/01_01_DockerOverview.md) already has the full comparison table. This section adds the course's diagrams and what ECS changes.

#### Four applications on VMs

On a server running a hypervisor, each application gets its own VM. Each VM runs a complete operating system, even if all four are the same one.

```mermaid
flowchart TB
    subgraph SERVER["Physical server"]
        subgraph HV["Hypervisor (VMware ESXi or Hyper-V)"]
            subgraph VM1["VM 1"]
                A1["App 1 + libraries"] --- OS1["Full OS"]
            end
            subgraph VM2["VM 2"]
                A2["App 2 + libraries"] --- OS2["Full OS"]
            end
            subgraph VM3["VM 3"]
                A3["App 3 + libraries"] --- OS3["Full OS"]
            end
            subgraph VM4["VM 4"]
                A4["App 4 + libraries"] --- OS4["Full OS"]
            end
        end
    end
    classDef os fill:#cf222e,stroke:#ff7b72,color:#ffffff
    class OS1,OS2,OS3,OS4 os
```

Four operating systems means four times the memory, CPU, and disk spent on operating systems alone.

#### Four applications in containers

On a container host, there is one operating system. A container engine sits on top of it, and the four containers share that one kernel.

```mermaid
flowchart TB
    subgraph HOST["Container host (physical server or VM)"]
        C1["Container 1<br/>App + libraries"]
        C2["Container 2<br/>App + libraries"]
        C3["Container 3<br/>App + libraries"]
        C4["Container 4<br/>App + libraries"]
        ENG["Container engine (Docker)"]
        OS["One operating system and kernel<br/>the container host OS"]
        C1 --> ENG
        C2 --> ENG
        C3 --> ENG
        C4 --> ENG
        ENG --> OS
    end
    classDef ct fill:#1a7f37,stroke:#3fb950,color:#ffffff
    classDef os fill:#1f6feb,stroke:#58a6ff,color:#ffffff
    class C1,C2,C3,C4 ct
    class ENG,OS os
```

#### What is shared and what is not

Two different things are shared, and the course mixes them together:

1. **The kernel.** Every container on the host uses the host's one kernel.
2. **Image files.** If three containers start from the same image, they share that image's files. The image files are read-only, so no container can change them.

Each container also gets its own thin writable layer on top. When the app writes a file, the file goes into that container's own layer. The other containers do not see it. When you delete the container, its writable layer is deleted too, and the image stays unchanged.

Think of a printed worksheet under a sheet of tracing paper. Three students share the same worksheet, but each writes on their own tracing paper. Throw away the tracing paper, and the worksheet is still clean.

#### Side by side

| | Virtual machine | Container |
|:---|:---|:---|
| Contains | A full OS, including its own kernel, plus the app | The app and its files; uses the host's kernel |
| Size | Gigabytes | Megabytes to a few hundred megabytes |
| Start time | Minutes, because the OS boots | Seconds, because only the app starts |
| Isolation | Strong: separate kernels | Weaker: shared kernel |

| Option | Use it when |
|:---|:---|
| Virtual machine | The app needs its own OS or kernel, a different OS from the host, or strong isolation. |
| Container | You run many small services, such as microservices, and want fast starts and dense packing. |

Containers and VMs often work together. In AWS, your containers usually run inside VMs: EC2 instances for ECS on EC2, or isolated virtual environments that AWS manages for Fargate.

> **Remember this:** VMs each carry a whole OS. Containers share one kernel and add only a thin layer each.

---

### 4. The container host

#### What a container host needs

A container host is the machine that runs the containers. It can be a physical server or a VM. It needs two things:

1. **A compatible operating system**, the container host OS. Linux containers need a Linux kernel. Windows containers need a Windows host.
2. **A container engine**, such as Docker, installed on that OS.

The course says the standard OS "must be declared." This means your team picks one operating system for its container hosts and installs it the same way on all of them.

#### Photon OS, in the course's VMware example

The course mentions Photon OS. Photon OS is VMware's small Linux operating system. VMware describes it as delivering "just enough of a Linux operating system to efficiently run containers" ([Photon OS](https://vmware.github.io/photon/)). A company that runs VMware vSphere can create VMs with Photon OS. Those VMs then act as container hosts.

This course uses AWS, so you will not use Photon OS. The AWS equivalents are in section 6.

---

### 5. From source code to running container

#### The five ingredients

The course's slide names five pieces. Here they are with the Python app:

| Piece | Plain meaning | In the Python app |
|:---|:---|:---|
| Source code | The program you wrote. | `app\app.py` |
| Dependencies | What the code needs, including the base OS files. | Ubuntu files and Python 3, listed in the `Dockerfile` |
| Container engine | The software that builds and runs containers. Think of it as a factory. | Docker on your laptop |
| Image | The finished template, built once. Think of it as a mould. | An image named `python-app` |
| Registry | The warehouse that stores images. | Docker Hub, or Amazon ECR on AWS |

#### Step by step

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

1. **The developer writes the source code.** `app.py` lives on the developer's laptop.
2. **The developer defines the dependencies.** The `Dockerfile` says: start from Ubuntu, install Python 3, copy the code in.
3. **The container engine builds the image.** On the laptop, in the `Python_App` folder, the developer runs:

   ```powershell
   # build: create an image from a Dockerfile
   # -t python-app: name (tag) the image "python-app"
   # -f Dockerfile: use this Dockerfile
   # app: the build folder; COPY . /app copies this folder's files, so app.py lands at /app/app.py
   docker build -t python-app -f Dockerfile app
   ```

4. **The developer pushes the image to a registry.** Pushing uploads the image so other machines can download it. [Publishing an image in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/04_DockerImage/04_01_Introduction.md) shows the Docker Hub steps. Pushing to Amazon ECR comes later in this course.
5. **A container host runs containers from the image.** Any host with a container engine pulls the image and starts it. One image can start many identical containers.

   ```powershell
   # run: start a container from the image; --rm deletes the container when it exits
   docker run --rm python-app
   ```

   Output:

   ```text
   Pranam from python app!
   ```

#### Image versus container

An image is like a cake mould. A container is a cake made from it. You make the mould once and bake as many cakes as you need. Changing one cake does not change the mould.

> **Remember this:** Build the image once, store it in a registry, run it as many containers as you need.

---

### 6. How this maps to ECS and Fargate

The course does not cover this yet, but it is useful to know where each piece lives on AWS.

#### The AWS name for each piece

| General term | On AWS | AWS service |
|:---|:---|:---|
| Registry | Amazon ECR, a "managed container image registry service" ([Amazon ECR docs](https://docs.aws.amazon.com/AmazonECR/latest/userguide/what-is-ecr.html)) | ECR |
| Container host | An EC2 instance, or AWS-managed capacity with Fargate | EC2 or Fargate |
| Container host OS | The Amazon ECS-optimized AMI, which comes "preconfigured with the requirements" to run containers ([ECS-optimized AMI docs](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs-optimized_AMI.html)) | EC2 |
| Running the containers | Amazon ECS starts, stops, and places containers | ECS |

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

#### Who manages the container host

| | ECS on EC2 | ECS on Fargate |
|:---|:---|:---|
| Who runs the container host | You. You launch EC2 instances, patch them, and scale them. | AWS. You never see the host. |
| Container host OS | You choose an AMI, usually the Amazon ECS-optimized AMI. | AWS chooses. Fargate supports Linux and Windows containers. |
| Kernel sharing | Containers on one EC2 instance share its kernel. | "Each Fargate task has its own isolation boundary and does not share the underlying kernel" with another task ([Fargate docs](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html)). |
| Use it when | You need control of the host, such as GPUs, a specific instance type, or the lowest cost at steady high load. | You want no servers to manage, or each task needs strong isolation. |

A *task* is ECS's word for one or more containers running together. Later lessons cover tasks in detail.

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

No. The file goes into that container's own writable layer. The image files underneath are shared and read-only, and each container has its own separate writable layer.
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
- On AWS, a host pulls the image from ECR each time it starts a new container on a fresh machine. Large images slow down scaling.

#### Data

- The writable layer disappears with the container. Store anything you need to keep in a database, a volume, or Amazon S3.
- ECS replaces failed containers with new ones, so never rely on files written inside a container.

#### Security

- Containers on one host share its kernel. A kernel flaw could affect them all. On ECS on EC2, keep the host AMI patched.
- **Warning:** The Amazon Linux 2 versions of the ECS-optimized AMI reached end of life on June 30, 2026. Use the Amazon Linux 2023 version for new EC2 container hosts.

#### Cost

- Containers pack many services onto one host, which uses hardware better than one VM per service.
- Amazon ECR charges for stored image data, so delete old images you no longer need.

---

### Recap

- Software breaks when it moves because environments differ in versions, security rules, and networks.
- A container packs the app with its runtime, libraries, and config, so it runs the same everywhere.
- A container has no kernel of its own. It shares the host's kernel but usually carries OS files.
- VMs each run a full OS. Containers are smaller, faster to start, and lighter, with weaker isolation.
- Containers from one image share its read-only files, and each gets its own writable layer.
- A container host needs a compatible OS and a container engine.
- Code plus dependencies become an image, the image goes to a registry, and hosts run containers from it.
- On AWS, the registry is ECR, the host is EC2 or Fargate, and ECS runs the containers.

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

  Most of the size comes from Ubuntu's files and Python 3, not from `app.py`.
- [ ] **See the writable layer.** Start a container that stays running, write a file, and check it is gone in a new container:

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
| [← Lesson 4: Intro to Microservices](04-intro-to-microservices.md) | [Course index](../README.md) | Lesson 6 (notes not written yet) |
