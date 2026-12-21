# Section 3 — Introduction to EKS: summary

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 3:** Introduction to EKS &nbsp;·&nbsp; **Covers:** Lessons 21 to 27 so far

| Previous | Course | Lessons |
|:---|:---:|---:|
| [← Section 2 summary](../02-ecs/README.md) | [Course index](../README.md) | [First lesson: What is EKS? →](21-what-is-eks.md) |

This page sums up Section 3 around five goals. Read it top to bottom in about ten minutes. Each part links to the lessons that teach it in full.

---

**Goals**

After this section, you should be able to:

1. [Clearly explain the relationship between container, pod, worker node, and cluster.](#1-container-pod-worker-node-cluster)
2. [Explain the role of the control plane in scheduling and orchestration.](#2-the-control-plane-schedules-and-orchestrates)
3. [Explain how a Deployment and a ReplicaSet enforce desired state.](#3-deployments-and-replicasets-enforce-desired-state)
4. [Explain how scaling works when traffic increases.](#4-scaling-when-traffic-increases)
5. [Explain how a Service of type LoadBalancer exposes pods to external traffic.](#5-a-loadbalancer-service-exposes-pods)

Also on this page: [6. Follow the whole journey](#6-follow-the-whole-journey-from-image-to-load-balanced-app), [Tools](#tools), [Common mix-ups](#common-mix-ups), and [Lessons in this section](#lessons-in-this-section).

---

### 1. Container, pod, worker node, cluster

Each layer sits inside the next one. A container runs inside a pod, a pod runs on a worker node, and worker nodes make up a cluster.

| Layer | What it is | On Amazon EKS |
|:---|:---|:---|
| Container | A running copy of an image | Its image comes from Amazon ECR or Docker Hub |
| Pod | The smallest thing Kubernetes runs: one or more containers | Gets one private IP address from your VPC |
| Worker node | A computer that runs pods | An EC2 instance in your VPC, or Fargate |
| Cluster | The worker nodes plus the control plane that manages them | One AWS Region |

![Your application is built into a Docker image, stored in Amazon ECR, and run as a pod on a worker node, which is an EC2 instance](../images/26-image-to-pod.png)

Rules to remember:

- Kubernetes never runs a container on its own. Every container runs inside a pod.
- All containers in one pod share its IP address. They reach each other at `localhost`, so each must use a different port.
- Separate pods can all use the same port, such as 80, because each pod has its own IP address.
- A pod always runs whole on one worker node. Most pods hold one container.

#### How a container gets wrapped in a pod

The container is not converted into a pod. The pod is created first, as an empty shell with its own network. The container is then started inside that shell.

Think of a hotel. The pod is the room, with one room number (the IP address). The containers are the guests. The room exists before the guests check in, and every guest in it shares the room number.

##### Let's follow what happens on the worker node

1. A pod record names the image `my-web-api:1.0` and port 8080. The scheduler has assigned it to node 1.
2. The kubelet on node 1 sees the new pod, and asks containerd to create the pod's shell (its *sandbox*).
3. containerd creates the sandbox: a private network space for the pod, held open by a tiny "pause" container.
4. The Amazon VPC CNI plugin gives that network space one private IP address from the VPC, such as `10.0.1.15`.
5. containerd pulls `my-web-api:1.0` from Amazon ECR, then starts the container *inside* the sandbox.
6. The container now uses the pod's IP address. A second container in the same pod would join the same space, on another port.

So "wrapping" means this: every container in a pod lives inside the pod's one network space and shares its address.

#### Say it in your own words

"An image is stored in a registry such as Amazon ECR. When Kubernetes runs it, it first creates a pod, a shell with one IP address. Then it starts the container inside that shell. The pod runs on a worker node, which on EKS is an EC2 instance, and many worker nodes plus the control plane form the cluster."

Full lessons: [Lesson 25](25-pods-services-and-nodes.md), [Lesson 26](26-understanding-kubernetes-pods.md).

---

### 2. The control plane schedules and orchestrates

The control plane is the cluster's "brain". It stores what you asked for, decides which worker node runs each pod, and fixes any difference between what you asked for and what is running. On EKS, AWS runs it for you.

| Part | Its job |
|:---|:---|
| API server | The front door. Every request from you, kubectl, and the nodes goes through it. |
| etcd | The database. It stores the desired state and the current state. |
| Scheduler | Picks a worker node with enough free CPU, memory, and IP addresses for each new pod. |
| Controller manager | Compares desired with current state, and asks for fixes when they differ. |

On each worker node, the *kubelet* asks the API server which pods belong there, and *containerd* starts their containers.

#### Let's follow what happens when you ask for pods

1. You run `kubectl apply`. kubectl sends the file to the cluster's API server endpoint.
2. The API server checks you are allowed, and saves the desired state in etcd.
3. A controller sees pods wanted but missing, and creates pod records.
4. The scheduler picks a worker node for each pod, and records its choice.
5. The kubelet on each chosen node sees its new pod. containerd pulls the image and starts the container.
6. The kubelet reports "running", and the API server saves that in etcd.

#### How the scheduler picks a node

*Scheduling* means choosing a worker node for each new pod. The scheduler does it in two rounds.

1. **Filter.** It drops every node that cannot run the pod. Examples: not enough free CPU or memory for the pod's requests, already at its maximum number of pods, or a missing label the pod asks for.
2. **Score.** It ranks the nodes that are left. For example, it prefers nodes that spread the app's pods apart, and nodes with more free room.
3. **Bind.** It records the winner through the API server: "pod 3 runs on node 2".
4. If no node passes the filter, the pod waits as `Pending`. EKS Auto Mode then adds an EC2 instance.

#### Scheduling versus orchestration

| Word | What it means | Who does it |
|:---|:---|:---|
| Scheduling | Choosing a node for each new pod, once | The scheduler |
| Orchestration | Keeping everything as you asked, all the time: placing, replacing, scaling, and rolling out | The whole control plane, mostly its controllers |

#### Scheduler or load balancer?

**Important:** These two are easy to mix up. They answer different questions, at different times.

| | Scheduler | Service and its load balancer |
|:---|:---|:---|
| Question it answers | Where does each pod *run*? | Which pod gets each *request*? |
| When it acts | Once, when a pod is created | On every customer request |
| Where it lives | The control plane | A Kubernetes Service, plus an AWS load balancer |

**Important:** If the control plane becomes unreachable, running pods keep running. Only changes wait: no new pods start, and failed pods are not replaced.

On EKS, the control plane runs in an AWS-owned account, across three Availability Zones. It costs $0.10 per cluster per hour on standard support.

#### Say it in your own words

"The control plane is the cluster's brain, and on EKS AWS runs it. The API server takes every request and stores the desired state in etcd. The scheduler picks a node for each new pod, by filtering out nodes without room, then scoring the rest. The controllers keep comparing desired with actual state and fix any gap, which is orchestration. The load balancer is not part of this. It only routes requests to pods that are already running."

Full lesson: [Lesson 21](21-what-is-eks.md).

---

### 3. Deployments and ReplicaSets enforce desired state

*Desired state* is what you asked for, such as "five pods of the 2048 game". You write a Deployment. The Deployment creates a ReplicaSet. The ReplicaSet creates the pods and keeps their number right.

| Object | Its job | Created by |
|:---|:---|:---|
| Deployment | Holds the desired state, and rolls out new versions | You, with a YAML file |
| ReplicaSet | Keeps exactly the right number of pods running | The Deployment |
| Pod | Runs the container | The ReplicaSet |

#### Let's follow what happens when a pod fails

1. Five pods are running. The ReplicaSet wants five.
2. The EC2 instance under one pod fails, and that pod is gone.
3. The ReplicaSet counts four matching pods, and creates one new pod from the pod template.
4. The scheduler places it on a healthy node. Five pods are running again.

How the pieces find each other:

- The ReplicaSet counts pods by *label*, such as `app.kubernetes.io/name: app-2048`, not by name.
- In the Deployment, `spec.selector.matchLabels` must match `spec.template.metadata.labels`.
- A pod you create by hand with a matching label gets adopted. If that makes too many pods, the ReplicaSet deletes one.
- Deleting a ReplicaSet deletes its pods. The Deployment then creates a new ReplicaSet.
- Put an app's objects in one *namespace*, such as `game-2048`. `kubectl delete namespace game-2048` then removes all of them.

#### Rolling updates

A *rolling update* replaces old pods with new ones a few at a time, so the app never fully stops. It is the main reason you write a Deployment, not a ReplicaSet.

##### Let's follow what happens when you change the image version

1. You change the image tag in the Deployment file from `my-web-api:1.0` to `my-web-api:1.1`, and run `kubectl apply`.
2. The Deployment creates a **new** ReplicaSet for version 1.1. The old ReplicaSet still runs the 1.0 pods.
3. The Deployment grows the new ReplicaSet by a few pods, and waits until they are ready.
4. It then shrinks the old ReplicaSet by a few pods. Steps 3 and 4 repeat until every pod runs 1.1.
5. The old ReplicaSet stays, with zero pods. That is what lets you undo the update.

| Setting (default) | What it means |
|:---|:---|
| `maxUnavailable: 25%` | At least 75% of the desired pods keep running during the update |
| `maxSurge: 25%` | At most 125% of the desired pods run at once |

```powershell
# Watch the rollout until it finishes
kubectl rollout status deployment/my-web-api

# The new version is bad: switch back to the old ReplicaSet
kubectl rollout undo deployment/my-web-api
```

#### Say it in your own words

"I write a Deployment with the image and the number of replicas. The Deployment creates a ReplicaSet, which keeps exactly that many pods with the matching label. If a pod dies, the ReplicaSet creates a new one. When I change the image, the Deployment creates a new ReplicaSet and moves pods over a few at a time, which is a rolling update."

Full lessons: [Lesson 25](25-pods-services-and-nodes.md#3-deployments), [Lesson 27](27-understanding-kubernetes-deployments.md).
Official docs: [Kubernetes Deployments: rolling update](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#rolling-update-deployment).

---

### 4. Scaling when traffic increases

Scaling out means running more identical pods, so the work is shared. You add pods, not more containers inside one pod.

#### Let's follow what happens when you scale from three pods to six

1. Traffic rises. You change `replicas` in the Deployment from 3 to 6, and apply it.
2. The ReplicaSet sees three pods too few, and creates three new pod records.
3. The scheduler places new pods on worker nodes that still have room.
4. When every node is full, the remaining pods wait in the `Pending` state.
5. EKS Auto Mode, or a node autoscaler you installed, launches a new EC2 instance.
6. The new instance joins as a worker node, and the waiting pods start on it.

| What scales | How | Who does it |
|:---|:---|:---|
| Pods | Change `replicas`, or let *horizontal pod autoscaling* change it from CPU use | You, or Kubernetes |
| Worker nodes | Add EC2 instances when pods are `Pending`, remove empty ones | Auto Mode, or a node autoscaler such as Karpenter |

How many pods fit on one node depends on its EC2 instance type: CPU, memory, and IP addresses. With default Amazon VPC CNI settings, a `t3.medium` holds at most 17 pods.

#### Manual and automatic scaling

| Way | How it works | Use it when |
|:---|:---|:---|
| Manual | You change `replicas` in the Deployment | Traffic is predictable, such as a planned sale |
| Automatic | The Horizontal Pod Autoscaler (HPA) changes `replicas` for you, based on CPU or memory use | Traffic rises and falls without warning |

The HPA checks the pods' average CPU use, about every 15 seconds. Above the target, it adds pods. Below it, it removes pods, but never past the minimum and maximum you set.

The HPA works only when two things are in place:

1. **The Kubernetes Metrics Server is installed.** It collects each pod's CPU and memory use. EKS does not install it by default. You add it as an EKS add-on. Without it, the HPA sees no figures and never scales.
2. **The pod template sets `resources.requests`.** The HPA measures CPU as a percentage of each pod's request. With no request, there is no percentage.

**Important:** The HPA adds pods, not worker nodes. When the nodes are full, the new pods wait as `Pending` until EKS Auto Mode, or a node autoscaler such as Karpenter, adds EC2 instances.

```powershell
# Manual: set the Deployment to 6 pods
kubectl scale deployment/my-web-api --replicas=6

# Automatic: keep average CPU near 50% of each pod's request, with 3 to 10 pods
#   --cpu-percent   the target average CPU use, as a percentage of the request
#   --min / --max   the fewest and most pods allowed
kubectl autoscale deployment/my-web-api --cpu-percent=50 --min=3 --max=10

# See the HPA's current CPU reading and pod count
kubectl get hpa
```

**Important:** `kubectl scale` changes only the live Deployment, not your file. If you later run `kubectl apply` with a file that still says `replicas: 3`, the Deployment drops back to 3. Change the file. When an HPA manages a Deployment, remove `replicas` from the file, so the two do not fight.

#### Say it in your own words

"Scaling means more pods, not more containers in one pod. I raise `replicas` by hand, or the Horizontal Pod Autoscaler raises it from CPU use, which needs the Metrics Server and CPU requests. The scheduler places the new pods. When the nodes are full, pods wait as Pending, and Auto Mode adds EC2 instances."

Full lessons: [Lesson 26](26-understanding-kubernetes-pods.md#3-scaling-out-with-more-pods), [Lesson 21](21-what-is-eks.md#4-the-data-plane-step-by-step).
Official docs: [Horizontal Pod Autoscaler on EKS](https://docs.aws.amazon.com/eks/latest/userguide/horizontal-pod-autoscaler.html), [Metrics Server on EKS](https://docs.aws.amazon.com/eks/latest/userguide/metrics-server.html), [Kubernetes HPA](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/).

---

### 5. A LoadBalancer Service exposes pods

Pod IP addresses change whenever Kubernetes replaces a pod. A *Service* gives a group of pods one stable address, and finds them by label. A Service of type `LoadBalancer` asks AWS for a real load balancer in front of the pods.

| Service type | Who can reach it | Use it when |
|:---|:---|:---|
| `ClusterIP` (the default) | Only pods inside the cluster | One app calls another inside the cluster |
| `NodePort` | Anyone who can reach a node, on a fixed port | You test quickly, or bring your own load balancer |
| `LoadBalancer` | Clients outside the cluster | Customers must reach the app |

The key lines of a `LoadBalancer` Service on EKS Auto Mode:

```yaml
metadata:
  annotations:
    service.beta.kubernetes.io/aws-load-balancer-scheme: internet-facing   # make the NLB public
spec:
  type: LoadBalancer        # ask AWS for a Network Load Balancer (NLB)
  selector:
    app: echoserver         # send traffic to every pod with this label
  ports:
    - port: 80              # clients connect to the NLB on port 80
      targetPort: 8080      # the NLB forwards to port 8080 in the container
```

#### Let's follow a customer's request

1. The customer's browser looks up the NLB's DNS name, which `kubectl get service` shows.
2. The browser sends the request to the NLB on port 80.
3. The NLB picks a healthy pod with the matching label, and forwards to port 8080.
4. The container answers. If a pod is replaced, the NLB's targets update, and traffic goes to healthy pods.

#### What address customers get

- On EKS, a `LoadBalancer` Service gets a **DNS name**, such as `k8s-default-myweb-abc123.elb.us-west-2.amazonaws.com`. It is not one fixed IP address.
- `kubectl get service` shows that name in the column labelled `EXTERNAL-IP`.
- Customers outside the VPC can reach it only if the NLB is **internet-facing**. Set the annotation `service.beta.kubernetes.io/aws-load-balancer-scheme: internet-facing`. Without it, the NLB can be internal.

**Important:** Each `LoadBalancer` Service creates its own billable load balancer. Without Auto Mode, EKS creates a Classic Load Balancer by default, unless you install the AWS Load Balancer Controller.

#### Say it in your own words

"Pod IP addresses change, so clients use a Service. The Service finds pods by label. A Service of type LoadBalancer makes AWS create a Network Load Balancer with a DNS name, set to internet-facing for public access. It forwards each request from port 80 to a healthy pod's container port, and picks up replacement pods automatically."

Full lesson: [Lesson 25](25-pods-services-and-nodes.md#4-services).
Official docs: [Network Load Balancers in EKS Auto Mode](https://docs.aws.amazon.com/eks/latest/userguide/auto-configure-nlb.html).

---

### 6. Follow the whole journey: from image to load-balanced app

This part joins the five goals into one story. It starts with a container image of `MyWebApi`, a .NET web API, and ends with customers reaching six copies of it.

**Important:** Keep two questions apart. *Where does each pod run?* The scheduler decides. *Which pod gets each request?* The Service and its load balancer decide.

#### Let's follow the image all the way

**Store the image**

1. You build `MyWebApi` into a Docker image on your laptop.
2. You push the image to Amazon Elastic Container Registry (Amazon ECR). ECR only stores it. Nothing runs yet.

**Tell the cluster what you want**

3. You write a Deployment file. It names the image in ECR and says `replicas: 3`.
4. You run `kubectl apply -f deployment.yaml`. kubectl sends the file to the cluster's API server.
5. The API server saves "three `MyWebApi` pods" in etcd. This is the desired state.

**Wrap the container in a pod**

6. The Deployment creates a ReplicaSet, whose only job is to keep three pods.
7. The ReplicaSet sees none and creates three pod records from the Deployment's pod template. Each says "one container, from this image, on port 8080".

The container is not converted into a pod. The pod is a wrapper that Kubernetes creates around the container. At this point the pods are only records, with no worker node yet.

**Give each pod a worker node**

8. The scheduler checks each worker node's free CPU, memory, and IP addresses, and picks a node for each pod.
9. The kubelet on each chosen node sees the new pod assigned to it.
10. The node pulls the image from Amazon ECR, using the node's IAM role for permission.
11. containerd starts the container inside the pod. The pod gets a private IP address from the VPC.

**Let customers in**

12. You apply a Service of type `LoadBalancer` that selects pods labelled `app: my-web-api`.
13. AWS creates a Network Load Balancer (NLB) with a DNS name.
14. A customer's request reaches the NLB on port 80. The NLB forwards it to one healthy pod on port 8080.

**Scale when traffic grows**

15. You change `replicas` to 6. The ReplicaSet creates three more pods, and the scheduler places them.
16. If every node is full, the extra pods wait as `Pending`. EKS Auto Mode adds an EC2 instance, and they start there.
17. The new pods carry the same label, so the Service sends traffic to them at once.

**Heal when something fails**

18. A node dies and takes one pod with it. The ReplicaSet counts five, wants six, and creates a new pod.
19. The scheduler places the new pod on a healthy node, and the Service starts sending it traffic.

#### Who does what

| Who | Their job in the journey |
|:---|:---|
| Amazon ECR | Stores the image |
| You, with kubectl | Send the Deployment and the Service to the cluster |
| Deployment and ReplicaSet | Keep the right number of pods |
| Scheduler | Chooses a worker node for each pod |
| kubelet and containerd | Pull the image and start the container on the node |
| Service and its load balancer | Send each customer request to a healthy pod |
| EKS Auto Mode | Adds EC2 instances when pods have nowhere to run |

#### The answer in five sentences

You push the image to Amazon ECR, then apply a Deployment that names the image and the replica count. The Deployment creates a ReplicaSet, which creates the pods, each wrapping one container. The scheduler places each pod on a worker node, and that node pulls the image and starts the container. A `LoadBalancer` Service gives the pods one public address and spreads requests across them. To scale, raise the replica count, and Auto Mode adds nodes when they are full.

---

### Tools

| Tool | What it talks to | Use it when |
|:---|:---|:---|
| `kubectl` | The cluster's Kubernetes API server | You deploy and check apps inside a cluster |
| `eksctl` | AWS services, such as AWS CloudFormation and Amazon EKS | You create, change, or delete the cluster itself |

kubectl must be within one minor version of the cluster, such as 1.35 to 1.37 for a 1.36 kubectl. Full lesson: [Lesson 24](24-install-kubectl-and-eksctl.md).

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "Amazon ECR holds the Deployment." | ECR only stores images. The Deployment is a YAML file you send to the cluster with kubectl. |
| "The load balancer spreads pods across worker nodes." | The scheduler places pods on nodes. The load balancer spreads *requests* across pods that already run. |
| "Kubernetes turns the container into a pod." | It creates the pod first, a shell with one IP address, then starts the container inside it. |
| "The Horizontal Pod Autoscaler adds worker nodes." | It adds pods. Auto Mode or a node autoscaler adds the EC2 instances. |
| "Each container in a pod gets its own IP address." | The pod has one IP address. Its containers share it and use different ports. |
| "To scale, add more containers to the pod." | Run more pods. A pod is one unit on one node. |
| "Deleting a pod stops my app." | The ReplicaSet starts a replacement. Delete the Deployment instead. |
| "A Kubernetes Service is like an ECS service." | An ECS service keeps tasks running, like a Deployment. A Kubernetes Service only gives pods an address. |
| "If the control plane goes down, my app goes down." | Running pods keep running. Only changes wait. |
| "EKS makes my app highly available." | EKS protects the control plane. You must spread worker nodes across Availability Zones. |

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
