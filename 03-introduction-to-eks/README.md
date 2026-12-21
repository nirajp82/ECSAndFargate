# Section 3 — Introduction to EKS: summary

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 3:** Introduction to EKS &nbsp;·&nbsp; **Covers:** Lessons 21 to 27 so far

| Previous | Course | Lessons |
|:---|:---:|---:|
| [← Section 2 summary](../02-ecs/README.md) | [Course index](../README.md) | [First lesson: What is EKS? →](21-what-is-eks.md) |

This page follows one app, `MyWebApi`, from start to finish, in the order things happen. At each stage it says what you do, what happens, and who decides.

---

**Goals**

After this section, you should be able to explain:

1. How a container, a pod, a worker node, and a cluster fit together. See [Stage 3](#stage-3-the-copies-start-on-ec2-instances).
2. What the control plane does, and when. See [The whole flow, step by step](#the-whole-flow-step-by-step), [When does the control plane decide?](#when-does-the-control-plane-decide) and [Stage 3](#stage-3-the-copies-start-on-ec2-instances).
3. How a Deployment and a ReplicaSet keep the right number of copies running. See [Stage 2](#stage-2-you-send-the-deployment) and [Stage 6](#stage-6-something-breaks).
4. How scaling works when traffic goes up. See [Stage 5](#stage-5-traffic-goes-up).
5. How a LoadBalancer Service lets customers reach your app. See [Stage 4](#stage-4-customers-arrive).

Short answers to all five, ready to say out loud, are in [The five goals in your own words](#the-five-goals-in-your-own-words).

---

### Words used on this page

| Word | Plain meaning |
|:---|:---|
| Pod | One running copy of your app. Your container runs inside it. |
| Worker node | An EC2 instance that runs copies of your app |
| Cluster | All your worker nodes, plus the control plane |
| Control plane | The part of the cluster that makes decisions. AWS runs it on EKS. |
| Scheduler | The part of the control plane that picks an EC2 instance for each new copy |
| Deployment | A file that says "run this image, and keep this many copies" |
| Service | Gives your copies one fixed address that customers can use |

---

### The whole flow, step by step

**Getting the app running**

1. You build your app into an image, and push it to **Amazon ECR**. ECR only stores it.
2. You write a **Deployment** file. It says which image to download from Amazon ECR, and how many **copies** of your app to run, for example three.
3. You send the file with `kubectl apply`. It arrives at the control plane's **API server**.
4. The API server saves "three copies of this image" in **etcd**, the control plane's notebook.
5. The Deployment creates a **ReplicaSet**. The ReplicaSet adds three copies (pods) to the control plane's list. Each copy has an **"EC2 instance" box that is still empty**.
6. The **scheduler** keeps checking that list for copies with an empty box. It finds the three new ones. For each, it picks an EC2 instance with free space and the right kind, and **writes that instance's name in the box**.
7. The **kubelet**, a helper on each EC2 instance, keeps checking the same list for copies with **its own instance's name** in the box. It finds one, downloads the image from Amazon ECR, and starts the container inside the copy.

**Letting customers in**

8. You create a **Service** of type `LoadBalancer`. AWS creates a load balancer with a web address.
9. Customers open that address. The load balancer sends each request to one of the running copies.

**Keeping it running**

10. The **ReplicaSet** keeps counting the copies. If one is lost, it creates a new one, and steps 6 and 7 happen again for it.

#### How steps 5, 6, and 7 connect

The ReplicaSet, the scheduler, and the kubelet never talk to each other. They all read and write **one shared list** of copies, kept by the API server. Think of order slips pinned to a kitchen board.

Here is one copy's slip on that list, step by step:

| After step | Copy | Image | EC2 instance box | Who wrote it |
|:---:|:---|:---|:---|:---|
| 5 | `my-web-api-1` | `my-web-api:1.0` | *(empty)* | The ReplicaSet |
| 6 | `my-web-api-1` | `my-web-api:1.0` | `B` | The scheduler |
| 7 | `my-web-api-1` | `my-web-api:1.0` | `B`, and now running | The kubelet on B |

- The **ReplicaSet** pins up a slip with the box empty.
- The **scheduler** looks for slips with an empty box, and writes an instance name in it.
- The **kubelet** on each EC2 instance looks for slips with its own name, and starts those copies.

**Important:** Nobody passes messages directly. Each part writes to the API server, and the next part notices the change there. The scheduler only picks the EC2 instance. It does not create copies, start containers, or keep counting.

| Who | Their one job |
|:---|:---|
| Amazon ECR | Stores the image |
| API server and etcd | Receive your request, and remember it |
| ReplicaSet | Creates the copies, and keeps the count right |
| Scheduler | Picks an EC2 instance for each new copy |
| kubelet | Downloads the image and starts the container on its EC2 instance |
| Load balancer | Sends each customer request to a running copy |

---

### The whole flow at a glance

| Stage | What you do | What happens | Who decides |
|:---:|:---|:---|:---|
| 1 | Push your image | Amazon ECR stores it. Nothing runs yet. | Nobody: the cluster does not know about it yet |
| 2 | Send the Deployment | The control plane writes down "three copies" | The control plane |
| 3 | (nothing) | Each copy is placed on an EC2 instance and started | The **scheduler** picks the EC2 instance |
| 4 | Create a Service | Customers' requests reach your copies | The load balancer picks a copy for each request |
| 5 | Ask for more copies | New copies start. More EC2 instances are added if needed. | The scheduler places them. EKS Auto Mode adds EC2 instances. |
| 6 | (nothing) | A lost copy is replaced | The control plane notices. The scheduler places the new copy. |
| 7 | Release a new version | Old copies are swapped for new ones, a few at a time | The scheduler places each new copy |

---

### When does the control plane decide?

The control plane has several parts. Each one does one job:

| Part of the control plane | Its job, in plain words |
|:---|:---|
| API server | The front desk. Every kubectl command arrives here first. |
| etcd | The notebook. It remembers what you asked for, such as "three copies". |
| Controller manager | Keeps counting the copies. If one is missing, it asks for a new one. |
| **Scheduler** | Picks an EC2 instance for each new copy |

The **scheduler** is the part that picks an EC2 instance. It acts **only when a new copy of your app must start**. That happens at a few moments, never on every customer request.

| Moment | Does the scheduler pick an EC2 instance? |
|:---|:---|
| You push an image to Amazon ECR | No. The cluster does not even see the push. |
| You send a Deployment (Stage 2) | **Yes**, once for each new copy |
| A customer request arrives (Stage 4) | No. The load balancer handles requests. |
| You ask for more copies (Stage 5) | **Yes**, for each extra copy |
| A copy or an EC2 instance breaks (Stage 6) | **Yes**, for the replacement copy |
| You release a new version (Stage 7) | **Yes**, for each new-version copy |

#### What about kubectl commands?

A kubectl command makes the scheduler pick an EC2 instance only if the command leads to **new copies** starting.

| kubectl command | What it does | Does the scheduler pick an EC2 instance? |
|:---|:---|:---|
| `kubectl apply -f deployment.yaml` | Sends your Deployment, or a change to it | **Yes**, if new copies are needed |
| `kubectl scale deployment/my-web-api --replicas=6` | Asks for more copies | **Yes**, for each extra copy |
| `kubectl delete pod <name>` | Deletes one copy | **Yes**, for the replacement copy |
| `kubectl rollout undo deployment/my-web-api` | Goes back to the old version | **Yes**, for each old-version copy |
| `kubectl get pods`, `kubectl describe pod <name>` | Only shows information | No. Nothing changes. |
| `kubectl apply -f service.yaml` | Creates the Service and load balancer | No. It starts no copies. |

**Important:** Once the scheduler places a copy on an EC2 instance, it stays there. The scheduler never moves a running copy, and never handles customer requests.

---

### Stage 1: You push the image

1. You build `MyWebApi` into a container image on your laptop.
2. You push the image to **Amazon ECR**, AWS's storage for images.

That is all. Amazon ECR only stores the image. The cluster does not know about it, and nothing runs yet.

---

### Stage 2: You send the Deployment

1. You write a Deployment file. It says: "run `MyWebApi` from Amazon ECR, and keep **three copies**".
2. You run `kubectl apply -f deployment.yaml`. kubectl sends the file to the control plane.
3. The control plane writes down "three copies of `MyWebApi`". This is called the **desired state**.
4. The Deployment creates a **ReplicaSet**. The ReplicaSet's only job is to keep exactly three copies.
5. The ReplicaSet creates three copies (pods). At this moment they exist only on paper. They are not on any EC2 instance yet.

#### How the Deployment says where to download the image

The Deployment has an `image` line. It holds the image's full address, and the first part of the address says where to download it from.

```yaml
containers:
  - name: my-web-api
    image: 123456789012.dkr.ecr.us-west-2.amazonaws.com/my-web-api:1.0
```

| Part of the address | What it tells you |
|:---|:---|
| `123456789012.dkr.ecr.us-west-2.amazonaws.com` | **Where**: Amazon ECR, in AWS account 123456789012, in the Oregon region (`us-west-2`) |
| `my-web-api` | **Which image**: the image's name in Amazon ECR |
| `1.0` | **Which version**: the tag |

If the address has no "where" part, such as `image: nginx:1.27`, the image comes from **Docker Hub**. The kubelet on the chosen EC2 instance reads this address and downloads the image from there (Stage 3).

**Good to know:**

- You only write the Deployment. Kubernetes creates the ReplicaSet and the copies for you.
- The ReplicaSet recognises its copies by a name tag called a **label**, such as `app: my-web-api`. In the Deployment file, the label under `selector` must match the label under `template`.
- Put all of one app's parts in one **namespace**, a named folder inside the cluster. Deleting the namespace deletes them all.

---

### Stage 3: The copies start on EC2 instances

This is the moment the **scheduler** picks an EC2 instance for each copy.

Imagine your cluster has three EC2 instances:

| EC2 instance | Free space | Kind | Can a copy go here? |
|:---|:---|:---|:---|
| A | Full | Linux | No: no space left |
| B | Plenty | Linux | **Yes** |
| C | Plenty | Windows | No: `MyWebApi` is a Linux app |

1. The **scheduler** looks for an EC2 instance with enough free space, of the right kind. It picks B, and writes that choice down.
2. The kubelet, a small helper program on each EC2 instance, sees that a new copy belongs to B.
3. EC2 instance B creates the copy (the pod) and gives it its own IP address.
4. B downloads the `MyWebApi` image from Amazon ECR.
5. B starts your container **inside** the copy.
6. The same happens for the other two copies.

![Your application is built into a Docker image, stored in Amazon ECR, and run as a pod on a worker node, which is an EC2 instance](../images/26-image-to-pod.png)

**Good to know:**

- The scheduler does not create EC2 instances, or install Linux or Windows on them. It only chooses among the ones that exist.
- If no EC2 instance fits, the copy waits (Kubernetes calls this `Pending`) until EKS Auto Mode adds one.
- A copy usually holds one container. If it holds two, they share one IP address, so each uses a different port.

---

### Stage 4: Customers arrive

Each copy has its own IP address, but those addresses change whenever a copy is replaced. So customers need one address that never changes.

1. You create a **Service** of type `LoadBalancer`. It says: "send traffic to every copy labelled `app: my-web-api`".
2. AWS creates a **Network Load Balancer** with a web address, such as `k8s-myweb-abc123.elb.us-west-2.amazonaws.com`.
3. A customer opens that address.
4. The load balancer sends the request to one of the three running copies.

#### How to create the Service

You create a Service with a **Kubernetes file**, the same kind of file as the Deployment, and send it with **kubectl**. You do not use CloudFormation for it.

| What you create | Tool |
|:---|:---|
| The VPC and the EKS cluster itself (AWS resources) | CloudFormation, eksctl, or the AWS console |
| The Deployment and the Service (things inside the cluster) | A Kubernetes YAML file, sent with `kubectl apply` |
| The AWS load balancer | Nobody, by hand. AWS creates it when the Service is created. |

**Step 1: Write the Service file**, next to your Deployment file.

```yaml
# File: C:\eks-demo\service.yaml
apiVersion: v1
kind: Service                      # this file creates a Service
metadata:
  name: my-web-api                 # the Service's name
  annotations:
    # make the load balancer public (reachable from the internet)
    service.beta.kubernetes.io/aws-load-balancer-scheme: internet-facing
spec:
  type: LoadBalancer               # ask AWS for a load balancer
  selector:
    app: my-web-api                # send traffic to copies with this label
  ports:
    - port: 80                     # customers connect on port 80
      targetPort: 8080             # your container listens on port 8080
```

**Important:** The `selector` label must match the label on your copies, set in the Deployment's `template`. That match is the only link between the Service and your copies.

**Step 2: Send both files to the cluster.**

```powershell
kubectl apply -f C:\eks-demo\deployment.yaml   # starts the copies
kubectl apply -f C:\eks-demo\service.yaml      # creates the Service; AWS creates the load balancer
```

**Step 3: Get the web address.**

```powershell
kubectl get service my-web-api
```

After a minute or two, the `EXTERNAL-IP` column shows a web address, such as `k8s-default-mywebapi-abc123.elb.us-west-2.amazonaws.com`. Customers use that address.

You can also put the Deployment and the Service in one file, separated by a line with three dashes (`---`). Then one `kubectl apply -f app.yaml` creates both.

**Clean up:** `kubectl delete -f C:\eks-demo\service.yaml` deletes the Service, and AWS deletes the load balancer.

**Important:** The control plane takes no part in a customer's request. The copies are already running on their EC2 instances. The load balancer just picks one of them.

**Good to know:**

- `kubectl get service` shows the web address. On EKS it is a web address (a DNS name), not one fixed IP address.
- To make the load balancer public, add `service.beta.kubernetes.io/aws-load-balancer-scheme: internet-facing` to the Service. Without it, it may work only inside your VPC.
- The default kind of Service, `ClusterIP`, can only be reached from inside the cluster.
- **Warning:** Each `LoadBalancer` Service creates its own load balancer, and AWS charges for it by the hour.

---

### Stage 5: Traffic goes up

1. More customers arrive. You change the number of copies from 3 to 6, or the **Horizontal Pod Autoscaler (HPA)** does it for you.
2. The ReplicaSet sees three copies but wants six. It creates three more.
3. The scheduler picks an EC2 instance for each new copy, as in Stage 3.
4. If every EC2 instance is full, the new copies wait. **EKS Auto Mode** adds an EC2 instance, and they start there.
5. The new copies have the same label, so the load balancer starts sending them requests.

![Before: one copy on one EC2 instance. After: four copies spread across three EC2 instances, all behind the same Service](../images/section3-scaling.png)

*Source: Kubernetes documentation (kubernetes.io), CC BY 4.0.*

**Good to know:**

- To scale, run more copies. Do not add more containers to one copy.
- The HPA needs two things: the **Metrics Server** add-on, which EKS does not install for you, and a CPU amount (`resources.requests`) in the copy's settings.
- The HPA adds copies, not EC2 instances. EKS Auto Mode, or a tool such as Karpenter, adds EC2 instances.
- `kubectl scale deployment/my-web-api --replicas=6` changes only the running cluster. If you later apply a file that still says 3, it goes back to 3.

---

### Stage 6: Something breaks

1. EC2 instance B breaks, and one copy is lost.
2. The controller manager keeps counting. It sees two copies, but you asked for three.
3. The ReplicaSet creates a new copy.
4. The scheduler picks a healthy EC2 instance for it, as in Stage 3.
5. The load balancer starts sending requests to the new copy. Nobody had to do anything.

**Good to know:**

- If you delete a copy yourself, the same thing happens: a new one starts. To stop the app, delete the Deployment.
- If the control plane itself stops working, the running copies keep running. Only changes wait.

---

### Stage 7: You release a new version

1. You change the image in the Deployment from version 1.0 to 1.1, and send it again.
2. The Deployment starts one copy of version 1.1. The scheduler picks an EC2 instance for it.
3. Once the new copy is ready, one old copy stops.
4. This repeats until every copy runs version 1.1. This is called a **rolling update**.

Your app stays up the whole time. By default, at least three quarters of your copies keep running during the update. If version 1.1 is bad, `kubectl rollout undo deployment/my-web-api` goes back to 1.0.

---

### The five goals in your own words

**Goal 1: Container, pod, worker node, cluster.** "My container runs inside a pod, which is one copy of my app. The pod runs on a worker node, which is an EC2 instance. All the worker nodes, plus the control plane, make the cluster."

**Goal 2: The control plane.** "The control plane makes the decisions, and AWS runs it on EKS. Its controller manager keeps counting the copies, and asks for a new one when one is lost. Its scheduler picks an EC2 instance with free space and the right kind for every new copy. It does not handle customer requests."

**Goal 3: Deployment and ReplicaSet.** "I write a Deployment that says which image and how many copies. It creates a ReplicaSet, which keeps exactly that many copies running and replaces any that die. For a new version, the Deployment swaps copies a few at a time."

**Goal 4: Scaling.** "To scale, I run more copies, by hand or with the Horizontal Pod Autoscaler. The control plane places the new copies. If the EC2 instances are full, EKS Auto Mode adds more."

**Goal 5: LoadBalancer Service.** "Copies come and go, so customers use a Service instead. A LoadBalancer Service makes AWS create a load balancer with a fixed web address. It sends each request to one of the running copies."

---

### Tools

| Tool | What it does | Use it when |
|:---|:---|:---|
| `kubectl` | Talks to the cluster | You deploy and check your app |
| `eksctl` | Talks to AWS | You create or delete the whole cluster |

Full lesson: [Lesson 24](24-install-kubectl-and-eksctl.md).

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "Pushing an image starts my app." | Amazon ECR only stores it. The app starts when you send a Deployment. |
| "The scheduler picks an EC2 instance for every customer request." | It picks only when a new copy must start. The load balancer handles requests. |
| "The Deployment says how many EC2 instances to run." | It says how many copies of your app (pods) to run. EC2 instances are the computers the copies run on. |
| "The ReplicaSet passes the copies to the scheduler." | The ReplicaSet writes the copies down through the API server. The scheduler notices them there. |
| "The scheduler keeps the right number of copies running." | That is the ReplicaSet's job. The scheduler only places new copies. |
| "The scheduler starts the container." | It only picks the EC2 instance. The kubelet on that instance starts the container. |
| "The scheduler installs Linux or Windows on the EC2 instances." | It only chooses among EC2 instances that already exist. |
| "To scale, add more containers to one copy." | Run more copies. |
| "The HPA adds EC2 instances." | It adds copies. EKS Auto Mode or Karpenter adds EC2 instances. |
| "Deleting a copy stops my app." | A new copy starts. Delete the Deployment instead. |

---

### Lessons in this section

| # | Lesson | Stages it covers |
|:---:|:---|:---|
| 21 | [What is EKS?](21-what-is-eks.md) | The control plane, Stage 3, Stage 6 |
| 22 | Install the AWS CLI (notes not written yet) | |
| 23 | EKS Basics (notes not written yet) | |
| 24 | [Install kubectl and eksctl](24-install-kubectl-and-eksctl.md) | Tools |
| 25 | [Pods, Services, and Nodes](25-pods-services-and-nodes.md) | Stages 2, 3, 4 |
| 26 | [Understanding Kubernetes Pods](26-understanding-kubernetes-pods.md) | Stages 3, 5 |
| 27 | [Understanding Kubernetes Deployments](27-understanding-kubernetes-deployments.md) | Stages 2, 6, 7 |

---

| Previous | Course | Lessons |
|:---|:---:|---:|
| [← Section 2 summary](../02-ecs/README.md) | [Course index](../README.md) | [First lesson: What is EKS? →](21-what-is-eks.md) |
