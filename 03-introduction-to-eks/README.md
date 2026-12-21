# Section 3 — Introduction to EKS: summary

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 3:** Introduction to EKS &nbsp;·&nbsp; **Covers:** Lessons 21 to 27 so far

| Previous | Course | Lessons |
|:---|:---:|---:|
| [← Section 2 summary](../02-ecs/README.md) | [Course index](../README.md) | [First lesson: What is EKS? →](21-what-is-eks.md) |

This page explains Section 3 in plain words, one goal at a time. Each goal starts with a short answer, then a picture, then the steps. The lessons linked at the end of each goal have the full detail.

The pictures come from the official Kubernetes documentation (kubernetes.io, licensed CC BY 4.0).

---

**Goals**

After this section, you should be able to:

1. [Explain how a container, a pod, a worker node, and a cluster fit together.](#goal-1-container-pod-worker-node-cluster)
2. [Explain what the control plane does to place and look after your app.](#goal-2-what-the-control-plane-does)
3. [Explain how a Deployment and a ReplicaSet keep the right number of copies running.](#goal-3-deployment-and-replicaset-keep-the-right-number-running)
4. [Explain how scaling works when traffic goes up.](#goal-4-scaling-when-traffic-goes-up)
5. [Explain how a LoadBalancer Service lets customers reach your app.](#goal-5-how-customers-reach-your-app)

Also on this page: [The whole journey in one story](#the-whole-journey-in-one-story), [Common mix-ups](#common-mix-ups), [Lessons in this section](#lessons-in-this-section).

---

### Goal 1: Container, pod, worker node, cluster

**Short answer:** Your app runs in a **container**. Kubernetes always puts the container inside a **pod**. The pod runs on a **worker node**, which on EKS is an EC2 instance. Many worker nodes, plus the "brain" that manages them, make a **cluster**.

Think of boxes inside boxes:

| Box | What it is, in plain words |
|:---|:---|
| Container | Your running app, made from an image |
| Pod | A small wrapper around the container. It gets its own IP address. |
| Worker node | A computer (an EC2 instance) that runs many pods |
| Cluster | All the worker nodes, plus the control plane that manages them |

#### The cluster

![A Kubernetes cluster: one control plane in the middle, and several nodes around it](../images/section3-cluster.png)

The small shape in the middle is the **control plane**, the brain. The big shapes are the **worker nodes**, where your app runs.

#### Inside one worker node

![One node holding four pods. Each pod has its own IP address, such as 10.10.10.1, and holds one or more containers](../images/section3-node-and-pods.png)

One worker node holds several pods. Each pod has its own IP address. Most pods hold one container. A pod can hold two when they must work closely together.

#### Step by step: how a container gets into a pod

1. You build your app into an **image**, and store it in **Amazon ECR** (AWS's storage for images).
2. You tell Kubernetes: "run this image".
3. Kubernetes creates a **pod** first, and gives it an IP address.
4. The worker node downloads the image from Amazon ECR.
5. The worker node starts the container **inside** that pod.

So the container is not "turned into" a pod. The pod is the wrapper, and the container runs inside it.

#### Good to know

- Containers in the same pod share one IP address. So each one must use a different port, such as 80 and 8080.
- Different pods can all use port 80, because each pod has its own IP address.
- A whole pod always runs on one worker node.

#### Say it in your own words

"My image is stored in Amazon ECR. When Kubernetes runs it, it creates a pod and starts my container inside it. The pod runs on a worker node, which is an EC2 instance. All the worker nodes, plus the control plane, make the cluster."

Full lessons: [Lesson 25](25-pods-services-and-nodes.md), [Lesson 26](26-understanding-kubernetes-pods.md).

---

### Goal 2: What the control plane does

**Short answer:** The control plane is the part of the cluster that makes decisions. It has two jobs:

1. **Pick a place for each copy of your app.** Your cluster has a few EC2 instances (worker nodes). When a new copy of your app (a pod) must start, the control plane chooses which EC2 instance it goes on.
2. **Keep checking, and fix problems.** If you asked for three copies and only two are running, it starts another one.

On EKS, AWS runs the control plane for you.

Think of a restaurant manager. The manager does not cook. The manager decides which cook makes each dish, and makes sure every order gets made.

#### Job 1: picking a place for each copy

Imagine your cluster has three EC2 instances, and a new copy of your app must start.

| EC2 instance | Free space | Kind | Can the copy go here? |
|:---|:---|:---|:---|
| A | Full | Linux | No: no space left |
| B | Plenty | Linux | **Yes** |
| C | Plenty | Windows | No: your app is a Linux app |

The control plane puts the copy on instance B. It looks for two things: enough free space, and the right kind of instance.

**Important:** The control plane does not create EC2 instances, and it does not install Linux or Windows on them. It only chooses among the instances that already exist. If none fits, the copy waits until a new instance is added.

#### Job 2: keep checking, and fix problems

1. You ask for three copies.
2. The control plane writes that down.
3. It keeps counting how many copies are really running.
4. If an EC2 instance breaks and one copy is lost, it counts two instead of three.
5. It starts a new copy, and picks a place for it (Job 1).

#### What is inside the control plane

![The control plane holds the API server, scheduler, controller manager, and etcd. Each node runs a kubelet and kube-proxy, and talks to the API server](../images/section3-control-plane.png)

*Source: Kubernetes documentation (kubernetes.io), CC BY 4.0.*

| Part | Its job, in plain words |
|:---|:---|
| API server | The front desk. All requests go through it. |
| etcd | The notebook. It remembers what you asked for. |
| Scheduler | Does Job 1: picks an EC2 instance for each new copy. |
| Controller manager | Does Job 2: keeps counting and fixing. |

On each EC2 instance, a small helper called the **kubelet** asks the control plane "what should I run?", then starts those copies.

#### Do not mix this up with the load balancer

| Question | Who answers it |
|:---|:---|
| Which EC2 instance should this copy **run** on? | The control plane (the scheduler) |
| Which copy should this customer **request** go to? | The load balancer (Goal 5) |

#### Good to know

- If the control plane stops working, copies that are already running keep running. Only changes wait.
- On EKS, the control plane costs $0.10 per cluster per hour.

#### Say it in your own words

"The control plane makes the decisions, and AWS runs it on EKS. When a new copy of my app must start, it picks an EC2 instance with free space and the right kind, Linux or Windows. It keeps counting the copies, and starts a new one if one is lost. The load balancer is different: it only sends customer requests to copies that are already running."

Full lesson: [Lesson 21](21-what-is-eks.md).

---

### Goal 3: Deployment and ReplicaSet keep the right number running

**Short answer:** You write a **Deployment**, a file that says "run this image, and keep three copies". The Deployment creates a **ReplicaSet**. The ReplicaSet's only job is to keep exactly three pods running. If one dies, it starts a new one.

Think of a boss and a supervisor. The boss (the Deployment) says "we need three workers on this job". The supervisor (the ReplicaSet) counts the workers all day, and calls in a new one when someone leaves.

![A Deployment holds a ReplicaSet. The ReplicaSet holds three pods labelled app: A. A Service finds the pods by the same label](../images/section3-deployment-replicaset-labels.png)

#### Who creates whom

| You write | It creates | Which creates |
|:---|:---|:---|
| Deployment | ReplicaSet | The pods |

You only ever write the Deployment. Kubernetes makes the rest.

#### Step by step: a pod dies

1. Three pods are running. The ReplicaSet wants three.
2. One worker node breaks, and one pod is lost.
3. The ReplicaSet counts two pods. It wants three.
4. It creates a new pod. The scheduler puts it on a healthy worker node.
5. Three pods are running again. Nobody had to do anything.

#### How the ReplicaSet knows which pods are "its" pods

It uses **labels**. A label is a name tag on a pod, such as `app: A` in the picture. The ReplicaSet counts every pod with its tag.

**Important:** In the Deployment file, the label in the `selector` must match the label in the pod `template`. Otherwise the ReplicaSet cannot find its own pods.

#### Updating to a new version (rolling update)

When you change the image to a new version, the Deployment does not stop everything at once. It swaps the pods a few at a time. This is called a **rolling update**, and your app stays up the whole time.

![Four steps of a rolling update. Old pods are replaced by new ones one at a time, and the Service keeps sending traffic to the pods that are running](../images/section3-rolling-update.png)

1. **Step 1:** All pods run the old version.
2. **Step 2:** One new pod starts, and one old pod stops.
3. **Step 3:** Another new pod replaces another old pod.
4. **Step 4:** All pods run the new version.

By default, at least three quarters of your pods keep running during an update. If the new version is bad, `kubectl rollout undo deployment/my-web-api` goes back to the old one.

#### Good to know

- Deleting a pod does not stop your app. The ReplicaSet just starts a new one. To stop the app, delete the Deployment.
- Put all the parts of one app in one **namespace**, a named folder inside the cluster. Deleting the namespace deletes everything in it.

#### Say it in your own words

"I write a Deployment that says which image to run and how many copies. The Deployment creates a ReplicaSet, and the ReplicaSet keeps that many pods running. It finds its pods by their label. If a pod dies, it starts a new one. When I change the version, the Deployment swaps the pods a few at a time, so the app never goes down."

Full lessons: [Lesson 25](25-pods-services-and-nodes.md#3-deployments), [Lesson 27](27-understanding-kubernetes-deployments.md).

---

### Goal 4: Scaling when traffic goes up

**Short answer:** To handle more traffic, you run **more pods**. You raise the number of copies (called `replicas`) in the Deployment. When the worker nodes are full, EKS adds more worker nodes.

Think of a shop at sale time. You open more tills (more pods). When the shop floor is full, you open another floor (more worker nodes).

![Before: one pod on one node. After: four pods spread across three nodes, all behind the same Service](../images/section3-scaling.png)

#### Step by step: traffic goes up

1. You change `replicas` from 1 to 4.
2. The ReplicaSet sees one pod but wants four. It creates three more.
3. The scheduler places the new pods on worker nodes that have room.
4. If no worker node has room, the new pods **wait**. Kubernetes calls this state `Pending`.
5. EKS Auto Mode sees the waiting pods, and adds a new EC2 instance as a worker node.
6. The waiting pods start on the new worker node. The Service sends traffic to them straight away.

#### Two ways to scale

| Way | How it works | Use it when |
|:---|:---|:---|
| By hand | You change `replicas` yourself | You know traffic will rise, such as before a sale |
| Automatic | The **Horizontal Pod Autoscaler (HPA)** watches how busy the pods are, and changes `replicas` for you | Traffic goes up and down without warning |

The HPA needs two things before it works:

1. **The Metrics Server.** This is a small add-on that measures how busy each pod is. EKS does not install it for you. You add it as an EKS add-on.
2. **A CPU amount in the pod's settings** (`resources.requests`). The HPA measures "how busy" as a share of that amount.

```powershell
# By hand: run 4 copies
kubectl scale deployment/my-web-api --replicas=4

# Automatic: keep CPU use around 50%, with between 3 and 10 copies
kubectl autoscale deployment/my-web-api --cpu-percent=50 --min=3 --max=10
```

#### Good to know

- **Important:** The HPA adds **pods**, not worker nodes. Adding worker nodes is the job of EKS Auto Mode, or a node autoscaler such as Karpenter.
- `kubectl scale` changes only the running cluster, not your file. If you later apply your file with `replicas: 3`, it goes back to 3. So change the file too.
- How many pods fit on one worker node depends on the EC2 instance size.

#### Say it in your own words

"To scale, I run more pods, not more containers in one pod. I raise `replicas` myself, or the Horizontal Pod Autoscaler does it based on CPU. That needs the Metrics Server and a CPU amount in the pod settings. When the worker nodes are full, the new pods wait, and Auto Mode adds EC2 instances."

Full lessons: [Lesson 26](26-understanding-kubernetes-pods.md#3-scaling-out-with-more-pods), [Lesson 21](21-what-is-eks.md#4-the-data-plane-step-by-step).
Official docs: [Horizontal Pod Autoscaler on EKS](https://docs.aws.amazon.com/eks/latest/userguide/horizontal-pod-autoscaler.html), [Metrics Server on EKS](https://docs.aws.amazon.com/eks/latest/userguide/metrics-server.html).

---

### Goal 5: How customers reach your app

**Short answer:** Pods come and go, and each new pod gets a new IP address. So customers need **one address that never changes**. A **Service** gives your pods that address. A Service of type `LoadBalancer` makes AWS create a real load balancer that customers on the internet can reach.

Think of a restaurant waiter. Customers never walk into the kitchen to find a cook. They give the order to the waiter, and the waiter passes it to whichever cook is free.

![Two Services. Service A sends traffic to one pod. Service B sends traffic to three pods on two nodes](../images/section3-services.png)

#### Step by step: a customer opens your website

1. You create a Service of type `LoadBalancer`. It says: "send traffic to every pod labelled `app: my-web-api`".
2. AWS creates a **Network Load Balancer** and gives it a web address, such as `k8s-myweb-abc123.elb.us-west-2.amazonaws.com`.
3. A customer types that address. The request reaches the load balancer on port 80.
4. The load balancer passes the request to one of your healthy pods, on the port your app listens on (for example 8080).
5. If a pod is replaced, the new pod has the same label. So the Service finds it, and sends it traffic too.

#### The three kinds of Service

| Kind | Who can reach it | Use it when |
|:---|:---|:---|
| `ClusterIP` (the default) | Only other pods inside the cluster | One app calls another inside the cluster |
| `NodePort` | Anyone who can reach a worker node, on a fixed port | Quick tests |
| `LoadBalancer` | Customers outside the cluster | A public website or API |

#### Good to know

- On EKS you get a **web address (a DNS name)**, not one fixed IP address. `kubectl get service` shows it.
- To make the load balancer public, add this line to the Service: `service.beta.kubernetes.io/aws-load-balancer-scheme: internet-facing`. Without it, the load balancer may only work inside your VPC.
- **Warning:** Every `LoadBalancer` Service creates its own load balancer, and AWS charges for each one by the hour. Delete the Service when you are done.

#### Say it in your own words

"Pod IP addresses change, so customers use a Service instead. The Service finds the pods by their label. A LoadBalancer Service makes AWS create a load balancer with a web address. The load balancer sends each request to a healthy pod, and picks up new pods by itself."

Full lesson: [Lesson 25](25-pods-services-and-nodes.md#4-services).
Official docs: [Network Load Balancers in EKS Auto Mode](https://docs.aws.amazon.com/eks/latest/userguide/auto-configure-nlb.html).

---

### The whole journey in one story

Here is everything together, from your image to customers using a scalable app.

1. You build `MyWebApi` into an image, and store it in **Amazon ECR**.
2. You write a **Deployment**: "run this image, three copies".
3. You send it to the cluster with `kubectl apply`.
4. The Deployment creates a **ReplicaSet**, which creates three **pods**.
5. The **scheduler** picks a **worker node** for each pod.
6. Each worker node downloads the image and starts the container inside its pod.
7. You create a **LoadBalancer Service**. AWS creates a load balancer with a web address.
8. Customers use that address. The load balancer sends each request to one of the pods.
9. Traffic goes up. You raise `replicas`, or the **HPA** does it for you.
10. When the worker nodes are full, **EKS Auto Mode** adds EC2 instances.
11. A pod dies. The **ReplicaSet** starts a new one, and the Service sends traffic to it.

| Who | Their job in the story |
|:---|:---|
| Amazon ECR | Stores the image |
| You, with kubectl | Send the Deployment and the Service to the cluster |
| Deployment and ReplicaSet | Keep the right number of pods |
| Scheduler | Chooses a worker node for each pod |
| Worker node | Downloads the image and runs the pods |
| Service and load balancer | Send each customer request to a pod |
| EKS Auto Mode | Adds EC2 instances when the worker nodes are full |

---

### Tools

| Tool | What it does | Use it when |
|:---|:---|:---|
| `kubectl` | Talks to the cluster | You deploy and check your apps |
| `eksctl` | Talks to AWS | You create or delete the whole cluster |

Full lesson: [Lesson 24](24-install-kubectl-and-eksctl.md).

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "Amazon ECR holds the Deployment." | ECR only stores images. You send the Deployment file to the cluster with kubectl. |
| "The load balancer decides which node a pod runs on." | The scheduler does that. The load balancer only sends requests to pods that are already running. |
| "Kubernetes turns the container into a pod." | It creates the pod first, then starts the container inside it. |
| "To scale, add more containers to the pod." | Run more pods. |
| "The HPA adds worker nodes." | It adds pods. EKS Auto Mode or a node autoscaler adds worker nodes. |
| "Deleting a pod stops my app." | The ReplicaSet starts a new one. Delete the Deployment instead. |
| "A Kubernetes Service is like an ECS service." | An ECS service keeps tasks running, like a Deployment. A Kubernetes Service only gives pods an address. |

---

### Lessons in this section

| # | Lesson | Goals it covers |
|:---:|:---|:---|
| 21 | [What is EKS?](21-what-is-eks.md) | 2 |
| 22 | Install the AWS CLI (notes not written yet) | |
| 23 | EKS Basics (notes not written yet) | |
| 24 | [Install kubectl and eksctl](24-install-kubectl-and-eksctl.md) | Tools |
| 25 | [Pods, Services, and Nodes](25-pods-services-and-nodes.md) | 1, 3, 5 |
| 26 | [Understanding Kubernetes Pods](26-understanding-kubernetes-pods.md) | 1, 4 |
| 27 | [Understanding Kubernetes Deployments](27-understanding-kubernetes-deployments.md) | 3 |

---

| Previous | Course | Lessons |
|:---|:---:|---:|
| [← Section 2 summary](../02-ecs/README.md) | [Course index](../README.md) | [First lesson: What is EKS? →](21-what-is-eks.md) |
