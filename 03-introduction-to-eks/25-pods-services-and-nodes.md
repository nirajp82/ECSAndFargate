# Lesson 25 — Pods, Services, and Nodes

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 3:** Introduction to EKS &nbsp;·&nbsp; **Completed:** December 20, 2026

| Previous | Course | Next |
|:---|:---:|---:|
| [← Install kubectl and eksctl](24-install-kubectl-and-eksctl.md) | [Course index](../README.md) | [Understanding Kubernetes Pods →](26-understanding-kubernetes-pods.md) |

---

**On this page**

| Section | What it covers |
|:---|:---|
| [Revision summary](#revision-summary) | The whole lesson on one screen |
| [Words to know](#words-to-know) | Every term, in plain words |
| [1. Nodes and clusters](#1-nodes-and-clusters) | Where your containers run |
| [2. Pods](#2-pods) | The smallest thing Kubernetes runs |
| [3. Deployments](#3-deployments) | The file that says how many pods to keep running |
| [4. Services](#4-services) | One stable address in front of changing pods |
| [5. Putting it together](#5-putting-it-together) | How the four pieces fit, and their ECS equivalents |
| [Common mix-ups](#common-mix-ups) | Wrong ideas beginners often have |
| [Test yourself](#test-yourself) | Four quiz questions |
| [Practical notes](#practical-notes) | Cost, defaults, and pitfalls |
| [My notes / practice](#my-notes--practice) | Hands-on tasks and cleanup |

---

### Revision summary

#### The four pieces

| Piece | What it is | On Amazon EKS |
|:---|:---|:---|
| Node | A computer that runs your pods | Usually an EC2 instance, or Fargate |
| Pod | One or more containers that share one IP address and storage, always on the same node | Each pod gets a private IP address from your VPC |
| Deployment | A YAML file that says which image to run and how many pods to keep | Applied with `kubectl apply -f` |
| Service | One stable name and address that sends traffic to a group of pods | Type `LoadBalancer` creates a Network Load Balancer in Auto Mode |

#### Who decides what

| Who | Decides |
|:---|:---|
| You | The Deployment and the Service files: image, pod count, ports |
| The control plane (run by AWS) | Which node each pod runs on, and when to replace a pod |
| The kubelet on each node | Starting and stopping the containers it was given |

#### Why pods need a Service

- A pod's IP address changes whenever Kubernetes replaces the pod.
- A Service picks its pods by *label*, such as `app: my-web-api`, not by IP address.
- Clients use the Service's address, which stays the same.

#### When to use each Service type

| Choice | Use it when | Example |
|:---|:---|:---|
| `ClusterIP` (the default) | Only other pods in the cluster call the app | An internal orders API |
| `NodePort` | You need a fixed port on every node, often for testing | A quick test from inside the VPC |
| `LoadBalancer` | Clients outside the cluster must reach the app | A public website |

#### Key settings in a LoadBalancer Service

- `port: 80` is the port clients connect to on the load balancer.
- `targetPort: 8080` is the port the container listens on.
- `service.beta.kubernetes.io/aws-load-balancer-scheme: internet-facing` makes the Network Load Balancer public.
- A load balancer is billed by the hour. Delete the Service when you finish.

#### Key takeaways

- **A teammate hard-codes a pod's IP address in another app. The next day, it breaks.** Kubernetes replaced the pod, and the new pod got a new IP address. Point the app at a Service instead.
- **A manager asks how many copies of the app will run.** Look at `replicas` in the Deployment file. Kubernetes keeps that many pods running, even when a node fails.
- **An ECS user asks what a pod is.** A pod is close to an ECS task in `awsvpc` mode. Both are a group of containers that share one IP address and run together.

---

### Words to know

| Term | Plain meaning |
|:---|:---|
| Cluster | One Kubernetes setup: a control plane plus the nodes it manages ([Lesson 21](21-what-is-eks.md)). |
| Control plane | The cluster's "brain". It stores what you want and decides where pods run. AWS runs it in EKS. |
| Node (worker node) | A computer that runs pods. In EKS, usually an EC2 instance. |
| Container runtime | The program on a node that starts and stops containers. EKS uses containerd. |
| Pod | One or more containers that share network and storage, and always run on the same node. |
| Manifest | A YAML file that describes what you want Kubernetes to create. |
| Deployment | A manifest that keeps a set number of identical pods running. |
| Replica | One copy of a pod. Three replicas means three identical pods. |
| Desired state | What you asked for, such as "three replicas". Kubernetes keeps making reality match it. |
| Label | A name and value attached to a pod, such as `app: my-web-api`, used to find it. |
| Service | A stable name and address that sends traffic to all pods with a matching label. |
| Amazon VPC CNI plugin | The EKS networking add-on that gives each pod a private IP address from your VPC. CNI stands for Container Network Interface. |
| Network Load Balancer (NLB) | An Elastic Load Balancing (ELB) load balancer that forwards network connections to targets. |
| DNS name | A web address, such as `abc123.elb.us-west-2.amazonaws.com`, that points to an IP address. |

---

### 1. Nodes and clusters

A node is a computer that runs your containers. A cluster is a group of nodes, plus the control plane that manages them.

Imagine you want customers to use `MyWebApi`, a .NET web API, running on Amazon Elastic Kubernetes Service (Amazon EKS). You want three copies running at all times, and one web address for customers. That goal needs four pieces:

1. Computers to run the containers: **nodes**.
2. A wrapper around each running copy: a **pod**.
3. A rule that keeps three copies running: a **Deployment**.
4. One address in front of the copies: a **Service**.

Think of a restaurant. The nodes are the kitchen stations. Each pod is one dish being cooked. The Deployment is the standing order, "always have three ready". The Service is the waiter who takes customers' orders to whichever dish is ready.

#### Worker nodes

A worker node's job is to run pods. Each node runs a container runtime, which starts the containers, and a kubelet, which takes instructions from the control plane. [Lesson 21](21-what-is-eks.md#4-the-data-plane-step-by-step) covers these programs.

In EKS, a worker node is usually an EC2 instance in your Virtual Private Cloud (VPC). You run several nodes, so the app survives when one fails. With Auto Mode, AWS picks the EC2 instance type and launches nodes when pods need room. With Fargate, AWS runs each pod on its own compute, and you see no node at all.

#### The control plane

The control plane's job is to decide which pod runs on which node. You never log in to it. You send it requests with kubectl ([Lesson 24](24-install-kubectl-and-eksctl.md)).

**Important:** In EKS, "node" in everyday talk means a worker node. The control plane also runs on computers, but AWS hides them, and they never run your pods.

---

### 2. Pods

A pod is one or more containers that Kubernetes always starts, stops, and places together, on one node. It is the smallest thing Kubernetes runs: Kubernetes never runs a container on its own, outside a pod.

Think of a pea pod. The peas (containers) grow together in one shell, and you pick them as one.

#### What the containers in one pod share

| Shared thing | What it means |
|:---|:---|
| Network | All containers in the pod have the same IP address. They reach each other at `localhost`. |
| Storage | They can mount the same volumes, so one container can read files another writes. |
| Node | They always run on the same node, and start and stop together. |

Most pods hold one container, such as one `MyWebApi` container. Put two containers in one pod only when they cannot work apart. An example is a helper that ships the web API's log files somewhere else.

#### Each pod gets its own IP address

In EKS, the Amazon VPC CNI plugin gives each pod a private IP address from your VPC. That makes a pod look like any other resource in the VPC. With Auto Mode, AWS runs this pod networking for you.

This is the same idea as an ECS task in `awsvpc` network mode. Such a task gets its own elastic network interface (ENI) and IP address ([Lesson 14](../02-ecs/14-ecs-awsvpc-networks.md)).

**Important:** A pod's IP address is not permanent. When a node fails, Kubernetes starts a new pod on another node, and the new pod gets a new IP address. Section 4 solves this.

A later lesson covers pods in more depth.

---

### 3. Deployments

A Deployment is a manifest that tells Kubernetes which container image to run and how many identical pods to keep running. Kubernetes then keeps that number running, replacing pods that fail.

You do not create pods one by one. You write the Deployment, and Kubernetes creates the pods from it.

#### A real Deployment file

This is a sample from the Amazon EKS Auto Mode documentation. You write it in a file such as `C:\eks-demo\inflate.yaml`. kubectl reads it and sends it to the API server.

```yaml
# File: C:\eks-demo\inflate.yaml
apiVersion: apps/v1                  # the Kubernetes API group that defines Deployments
kind: Deployment                     # what this file creates
metadata:
  name: inflate                      # the Deployment's name
spec:
  replicas: 1                        # keep 1 pod running at all times
  selector:
    matchLabels:
      app: inflate                   # this Deployment owns pods labelled app: inflate
  template:                          # the pattern for every pod it creates
    metadata:
      labels:
        app: inflate                 # each new pod gets this label
    spec:
      terminationGracePeriodSeconds: 0   # stop the pod at once when deleted
      nodeSelector:
        eks.amazonaws.com/compute-type: auto   # run only on EKS Auto Mode nodes
      securityContext:
        runAsUser: 1000              # run as an ordinary user, not root
        runAsGroup: 3000
        fsGroup: 2000
      containers:
        - name: inflate
          image: public.ecr.aws/eks-distro/kubernetes/pause:3.7   # a tiny image that just waits
          resources:
            requests:
              cpu: 1                 # reserve 1 virtual CPU (vCPU), so Auto Mode must find a node with room
          securityContext:
            allowPrivilegeEscalation: false   # the container cannot gain more rights
```

The `pause` image does nothing useful. The sample uses it only to make Auto Mode launch a node.

#### Let's follow what happens when you apply the Deployment

1. You run `kubectl apply -f C:\eks-demo\inflate.yaml`. kubectl sends the file to the cluster's API server.
2. The control plane saves the desired state: one `inflate` pod.
3. The control plane sees no pod exists, and creates one pod record from the `template`.
4. No node has 1 vCPU free, so Auto Mode launches a new EC2 instance as a node.
5. The control plane assigns the pod to that node. The node's kubelet starts the container.
6. If the node later fails, the control plane sees zero pods instead of one, and starts a new pod elsewhere.

**Important:** The Deployment and the pod are different things. Deleting a pod only makes the Deployment create a new one. To stop the app, delete the Deployment.

A later lesson covers Deployments in depth, including rolling updates.

---

### 4. Services

A Service gives a group of pods one stable name and address. Traffic sent to the Service goes to one of the pods behind it.

In the restaurant, customers never walk into the kitchen to find a cook. They give their order to the waiter, who passes it to whoever is free.

#### How a Service finds its pods

A Service does not list pod IP addresses. It lists a label, such as `app: echoserver`. Every running pod with that label receives traffic. When Kubernetes replaces a pod, the new pod carries the same label, so the Service finds it at once.

#### The three common Service types

| Type | Who can reach it | Use it when |
|:---|:---|:---|
| `ClusterIP` (the default) | Only pods inside the cluster | One app calls another inside the cluster |
| `NodePort` | Anyone who can reach a node, on a fixed port on every node | You test quickly, or bring your own load balancer |
| `LoadBalancer` | Clients outside the cluster, through an AWS load balancer | Customers must reach the app |

#### A real LoadBalancer Service

This sample is from the Amazon EKS Auto Mode documentation. It puts a public Network Load Balancer (NLB) in front of pods labelled `app: echoserver`.

```yaml
# File: C:\eks-demo\echoserver-service.yaml
apiVersion: v1
kind: Service                        # what this file creates
metadata:
  name: echoserver                   # the Service's name
  annotations:
    # make the NLB public. Without this, the load balancer can be internal (reachable only inside the VPC).
    service.beta.kubernetes.io/aws-load-balancer-scheme: internet-facing
spec:
  selector:
    app: echoserver                  # send traffic to every pod with this label
  ports:
    - port: 80                       # clients connect to the NLB on port 80
      targetPort: 8080               # the NLB forwards to port 8080 in the container
      protocol: TCP
  type: LoadBalancer                 # ask AWS for a load balancer
  loadBalancerClass: eks.amazonaws.com/nlb   # Auto Mode's NLB. Optional: Auto Mode uses it by default.
```

`port` and `targetPort` work like `docker run -p 80:8080` ([port mapping in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/03_DockerRun/02_PortMapping.md)).

After you apply it, `kubectl get service echoserver` shows a DNS name under `EXTERNAL-IP`, such as `k8s-default-echoserv-abc123.elb.us-west-2.amazonaws.com`. Customers use that name.

#### Let's follow a customer's request

1. A customer's browser looks up the NLB's DNS name and gets the NLB's IP addresses.
2. The browser sends the request to the NLB on port 80.
3. The NLB picks one healthy target: a pod labelled `app: echoserver`, or a node that passes traffic to one.
4. The request reaches that pod on port 8080. The container answers.
5. If that pod is replaced, the NLB's targets are updated, and the next request goes to a healthy pod.

The [Section 3 summary](README.md#stage-4-customers-access-your-application) explains the DNS name and the internet-facing setting.

**Important:** A Service of type `LoadBalancer` creates a real, billable AWS load balancer. Deleting the Service deletes the load balancer.

---

### 5. Putting it together

#### How the pieces relate

This view shows the four pieces at once. The Deployment creates the pods, the pods run on nodes, and the Service finds the pods by label.

```mermaid
flowchart LR
    user["Customer"]
    subgraph vpc["Your VPC, one AWS Region"]
        nlb["Network Load Balancer<br/>created by the Service"]
        subgraph n1["Node 1 (EC2 instance)"]
            p1["Pod<br/>app: my-web-api<br/>10.0.1.15"]
        end
        subgraph n2["Node 2 (EC2 instance)"]
            p2["Pod<br/>app: my-web-api<br/>10.0.2.31"]
            p3["Pod<br/>app: my-web-api<br/>10.0.2.44"]
        end
    end
    dep["Deployment<br/>replicas: 3"]
    user --> nlb
    nlb --> p1
    nlb --> p2
    nlb --> p3
    dep -. "creates and replaces" .-> p1
    dep -. "creates and replaces" .-> p2
    dep -. "creates and replaces" .-> p3
    style vpc fill:#2d4a2d,stroke:#7fbf7f,color:#ffffff
    style n1 fill:#1e3a5f,stroke:#5b9bd5,color:#ffffff
    style n2 fill:#1e3a5f,stroke:#5b9bd5,color:#ffffff
    style dep fill:#5a3a1e,stroke:#d5a05b,color:#ffffff
```

#### The same ideas in ECS

| Kubernetes on EKS | Closest ECS idea |
|:---|:---|
| Node | Container instance (an EC2 instance running the ECS agent) |
| Pod | Task |
| Pod template inside a Deployment | Task definition |
| Deployment with `replicas: 3` | ECS service with a desired count of 3 |
| Service of type `LoadBalancer` | An ECS service attached to an ELB load balancer |

**Important:** The word "service" means different things. An ECS service keeps tasks running, like a Deployment. A Kubernetes Service only gives pods an address.

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "A pod is the same as a container." | A pod wraps one or more containers that share an IP address and storage. Most pods hold one container. |
| "Containers in one pod can run on different nodes." | All containers in a pod always run on the same node. |
| "I can rely on a pod's IP address." | A replaced pod gets a new IP address. Use a Service. |
| "Deleting a pod stops my app." | The Deployment creates a new pod. Delete the Deployment to stop the app. |
| "A Kubernetes Service is like an ECS service." | An ECS service keeps tasks running, like a Deployment. A Kubernetes Service only routes traffic. |
| "Every Service is reachable from the internet." | The default type, `ClusterIP`, is reachable only inside the cluster. |

---

### Test yourself

<details>
<summary>1. What do the containers in one pod share?</summary>

They share one IP address, so they reach each other at `localhost`. They can share storage volumes. They always run on the same node and start and stop together.

</details>

<details>
<summary>2. A node fails. What happens to its pods, and who makes it happen?</summary>

The control plane sees fewer pods than the Deployment's `replicas`. It creates new pods on healthy nodes. The new pods get new IP addresses.

</details>

<details>
<summary>3. In a Service, what are port and targetPort?</summary>

`port` is where clients connect, such as port 80 on the load balancer. `targetPort` is where the container listens, such as 8080.

</details>

<details>
<summary>4. Which Service type would you use for an internal API that only other pods call?</summary>

`ClusterIP`, the default. It gives a stable address that only works inside the cluster.

</details>

You should be able to explain these without looking:

- What a node, a pod, a Deployment, and a Service each do.
- Why clients should call a Service instead of a pod's IP address.
- Which ECS idea matches each Kubernetes piece.

---

### Practical notes

#### Cost

- Nodes are billed as EC2 instances. Auto Mode also adds a fee for each instance it manages.
- Every Service of type `LoadBalancer` creates its own load balancer, billed by the hour. Ten such Services mean ten load balancers.

#### Defaults that surprise people

- A Service with no `type` is a `ClusterIP` Service, unreachable from outside the cluster.
- Set the scheme annotation to `internet-facing` when the load balancer must be public. Otherwise it may be internal.
- Auto Mode needs subnet tags to tell public subnets from private ones, before it can place a load balancer.
- Without Auto Mode, a `LoadBalancer` Service creates a Classic Load Balancer by default. Install the AWS Load Balancer Controller to get a Network Load Balancer instead.

#### Pitfalls

- Each pod uses one VPC IP address. Small subnets can run out of addresses before nodes run out of CPU.
- A Service with a label that matches no pod sends traffic nowhere. Check that the Service's `selector` matches the pod template's `labels`.

---

## My notes / practice

- [ ] Without looking, draw a cluster with two nodes, three pods, a Deployment, and a Service. Label who creates what.
- [ ] Write a one-line answer: why does `MyWebApi` need a Service, if its pods already have IP addresses?
- [ ] On an Auto Mode cluster (see [Lesson 21](21-what-is-eks.md#my-notes--practice)), apply the `inflate` Deployment and watch a node appear.

  **Warning:** The cluster costs $0.10 per hour, and the node Auto Mode launches is a billable EC2 instance. Delete everything the same day.

  ```powershell
  # List the nodes. A new Auto Mode cluster may show none.
  kubectl get nodes

  # Send the Deployment file to the API server
  kubectl apply -f C:\eks-demo\inflate.yaml

  # Watch events as Auto Mode launches a node and starts the pod. Press Ctrl+C to stop.
  #   -w              keep watching for new events
  #   --sort-by       list events in time order
  kubectl get events -w --sort-by '.lastTimestamp'

  # See the pod, and which node it landed on
  #   -o wide   add columns such as the pod's IP address and node name
  kubectl get pods -o wide
  ```

  Cleanup:

  ```powershell
  # Delete the Deployment and its pod. Auto Mode removes a node that stays empty for about 30 seconds.
  kubectl delete -f C:\eks-demo\inflate.yaml

  # Confirm no pods are left
  kubectl get pods

  # Then delete the cluster as in Lesson 21's practice task
  eksctl delete cluster -f C:\eks-demo\demo-auto.yaml
  ```

---

| Previous | Course | Next |
|:---|:---:|---:|
| [← Install kubectl and eksctl](24-install-kubectl-and-eksctl.md) | [Course index](../README.md) | [Understanding Kubernetes Pods →](26-understanding-kubernetes-pods.md) |
