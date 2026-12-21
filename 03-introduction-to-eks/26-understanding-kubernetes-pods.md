# Lesson 26 — Understanding Kubernetes Pods

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 3:** Introduction to EKS &nbsp;·&nbsp; **Completed:** December 20, 2026

| Previous | Course | Next |
|:---|:---:|---:|
| [← Pods, Services, and Nodes](25-pods-services-and-nodes.md) | [Course index](../README.md) | [Understanding Kubernetes Deployments →](27-understanding-kubernetes-deployments.md) |

---

**On this page**

| Section | What it covers |
|:---|:---|
| [Revision summary](#revision-summary) | The whole lesson on one screen |
| [Words to know](#words-to-know) | Every term, in plain words |
| [1. From image to running pod](#1-from-image-to-running-pod) | The layers: image, registry, container, pod, node, cluster |
| [2. One IP address per pod](#2-one-ip-address-per-pod) | How containers in one pod share an address, and why ports must differ |
| [3. Scaling out with more pods](#3-scaling-out-with-more-pods) | More pods on a node, then more nodes |
| [Common mix-ups](#common-mix-ups) | Wrong ideas beginners often have |
| [Test yourself](#test-yourself) | Four quiz questions |
| [Practical notes](#practical-notes) | Limits, security, and pitfalls |
| [My notes / practice](#my-notes--practice) | Hands-on tasks and cleanup |

---

### Revision summary

#### The layers, from inside out

| Layer | What it is | Where it lives on Amazon EKS |
|:---|:---|:---|
| Container image | The packaged app | A registry: Amazon ECR or Docker Hub |
| Container | A running copy of the image | Inside a pod |
| Pod | The smallest thing Kubernetes runs: one or more containers | On one worker node |
| Worker node | A computer that runs pods | An EC2 instance in your VPC |
| Cluster | The worker nodes plus the control plane | One AWS Region |

Kubernetes never runs a container on its own. Every container runs inside a pod.

#### One IP address per pod

- Each pod gets one private IP address from your VPC. Other pods in the cluster reach it at that address.
- All containers in a pod share that address. They reach each other at `localhost`.
- So each container in a pod must listen on a different port. The port decides which container gets a request.
- Separate pods can all use the same port, such as 80, because each pod has its own IP address.
- Most pods hold one container. A second, helper container in the same pod is called a *sidecar*.

#### Scaling out

1. More traffic arrives. You ask for more pods running the same image.
2. The control plane places the new pods on worker nodes that have room.
3. When the nodes are full, new pods wait in the `Pending` state.
4. A node autoscaler, or EKS Auto Mode, adds an EC2 instance. The waiting pods start on it.

How many pods fit on one node depends on its EC2 instance type: its CPU, memory, and IP addresses.

#### When to use one container or several per pod

| Choice | Use it when | Example |
|:---|:---|:---|
| One container per pod | Almost always. Each part of the app scales on its own. | `MyWebApi` alone |
| A sidecar in the same pod | The helper must share the app's network or files, and is useless alone | An nginx proxy in front of `MyWebApi` |
| A separate pod | The parts could run, scale, or fail on their own | A database, or a second API |

#### Key takeaways

- **A developer puts two web containers into one pod. Both listen on port 80.** The second one fails to start, because the port is already taken. Move one container to another port.
- **A teammate wants to scale the web API by adding a second container to the same pod.** That only makes a bigger pod. Run more pods instead.
- **A cluster runs out of room and new pods sit in Pending.** No node has enough CPU, memory, or IP addresses left. Add worker nodes, or let Auto Mode add them.

---

### Words to know

| Term | Plain meaning |
|:---|:---|
| Container image | A packaged app with everything it needs to run ([images in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/04_DockerImage/04_01_Introduction.md)). |
| Registry | A storage service for container images. |
| Amazon Elastic Container Registry (Amazon ECR) | AWS's registry. Its images live in your AWS account and Region. |
| Docker Hub | A public registry run by Docker, Inc. |
| Pod | One or more containers that share one IP address and storage, and always run on the same node. |
| Worker node | A computer that runs pods. In EKS, usually an EC2 instance. |
| Cluster | One Kubernetes setup: a control plane plus its worker nodes ([Lesson 21](21-what-is-eks.md)). |
| kubelet | The agent on each worker node that starts the pods assigned to that node. |
| containerd | The container runtime on EKS nodes. It pulls images and starts containers. |
| Sidecar | A helper container that runs in the same pod as the main app container. |
| `localhost` | The address a program uses to reach another program on its own network, here inside the same pod. |
| Port | A number from 0 to 65535 that says which program on an IP address gets the traffic. |
| `Pending` | A pod's state when it has been created but has no node to run on yet. |

---

### 1. From image to running pod

A pod wraps your containers so Kubernetes can place, start, and stop them as one unit. You never ask Kubernetes for a container on its own. You ask for a pod.

Imagine you built `MyWebApi`, a .NET web API, into an image and pushed it to Amazon ECR. Now you want it running on your Amazon Elastic Kubernetes Service (Amazon EKS) cluster. The image passes through several layers on the way.

![Your application is built into a Docker image, stored in Amazon ECR, and run as a pod on a worker node, which is an EC2 instance](../images/26-image-to-pod.png)

Think of shipping a product. The image is the product design. The container is one product built from it. The pod is the box it ships in. The worker node is the truck, and the cluster is the whole delivery fleet.

#### The image and the registry

The registry's job is to store your image until a worker node needs it. You build the image on your laptop, then push it to a registry. Both of these work with EKS:

| Registry | Use it when |
|:---|:---|
| Amazon ECR | Your own app images. Access is controlled by AWS Identity and Access Management (IAM). |
| Docker Hub | Public images, such as `nginx`, that someone else maintains |

#### The pod

The pod's job is to hold the containers and give them one IP address. You describe the pod in a YAML file called a *manifest*. kubectl sends it to the cluster's API server.

```yaml
# File: C:\eks-demo\my-web-api-pod.yaml
apiVersion: v1                       # the Kubernetes API version for Pods
kind: Pod                            # this file creates one pod
metadata:
  name: my-web-api                   # the pod's name
  labels:
    app: my-web-api                  # a label, so a Service can find this pod
spec:
  containers:
    - name: web-api
      # the image in Amazon ECR: account 123456789012, Region us-west-2, tag 1.0
      image: 123456789012.dkr.ecr.us-west-2.amazonaws.com/my-web-api:1.0
      ports:
        - containerPort: 8080        # the port MyWebApi listens on
```

In real projects you rarely create a pod file directly. A Deployment creates pods for you and replaces them when they fail ([Lesson 25](25-pods-services-and-nodes.md#3-deployments)). This lesson uses a plain pod file so the pod itself is easy to see.

#### The worker node and the cluster

The worker node's job is to run pods. In EKS it is an EC2 instance with the kubelet and containerd installed. A cluster usually has several worker nodes, so pods survive when one fails.

#### Let's follow what happens when you create the pod

1. You run `kubectl apply -f C:\eks-demo\my-web-api-pod.yaml`. kubectl sends the file to the API server.
2. The control plane's scheduler picks a worker node with enough free CPU, memory, and IP addresses.
3. The kubelet on that node sees a new pod assigned to it.
4. The Amazon VPC CNI plugin gives the pod a private IP address from the VPC, such as `10.0.1.15`.
5. containerd pulls `my-web-api:1.0` from Amazon ECR, using the node's IAM role for permission.
6. containerd starts the container inside the pod. The kubelet reports `Running` to the API server.

**Important:** In step 5, the node pulls the image, not you. If the node's IAM role lacks permission to read from Amazon ECR, the pod stays stuck with an `ImagePullBackOff` error.

---

### 2. One IP address per pod

A pod has exactly one IP address, however many containers it holds. Other pods in the cluster use that address to reach it.

#### Other pods reach it by its IP address

Each pod's IP address is a private address from your Virtual Private Cloud (VPC). Any other pod in the cluster can send traffic to it, such as `http://10.0.1.15:8080`.

**Important:** That address lasts only as long as the pod. A replacement pod gets a new address. That is why clients use a Service, not pod addresses ([Lesson 25](25-pods-services-and-nodes.md#4-services)).

#### Containers inside it share the address

All containers in a pod share one network. Think of a house with one street address. Letters reach the right person only because each has their own flat number. In a pod, the port is the flat number.

So, when a pod holds two containers:

- They reach each other at `localhost`, without leaving the pod.
- They must listen on different ports. Two containers cannot both use port 80 in one pod.

This is the same rule as for containers in one ECS task in `awsvpc` mode ([Lesson 14](../02-ecs/14-ecs-awsvpc-networks.md#a-task-with-several-containers)).

#### A pod with a sidecar

Most pods hold one container. Sometimes a helper must sit right next to the app. A common example is an nginx proxy that receives web traffic and passes it to the app. This helper is called a *sidecar*.

```yaml
# File: C:\eks-demo\my-web-api-with-proxy.yaml
apiVersion: v1
kind: Pod
metadata:
  name: my-web-api-with-proxy
spec:
  containers:
    - name: web-api                  # the main app container, from Amazon ECR
      image: 123456789012.dkr.ecr.us-west-2.amazonaws.com/my-web-api:1.0
      ports:
        - containerPort: 8080        # MyWebApi listens on 8080
    - name: proxy                    # the sidecar, from Docker Hub
      image: nginx:1.27
      ports:
        - containerPort: 80          # nginx listens on 80. It must differ from 8080.
```

nginx needs its own settings file to forward requests to `http://localhost:8080`. That file is left out here to keep the example short.

#### Let's follow a request into the pod

1. Another pod sends a request to `10.0.1.15`, port 80.
2. The request reaches the pod. Port 80 belongs to the `proxy` container, so nginx receives it.
3. nginx forwards the request to `localhost:8080`. The traffic never leaves the pod.
4. Port 8080 belongs to the `web-api` container, so `MyWebApi` handles it and replies to nginx.
5. nginx sends the reply back to the calling pod.

```mermaid
flowchart LR
    caller["Another pod<br/>in the cluster"]
    subgraph pod["Pod: one IP address, 10.0.1.15"]
        proxy["proxy container<br/>nginx, port 80"]
        api["web-api container<br/>MyWebApi, port 8080"]
        proxy -- "localhost:8080" --> api
    end
    caller -- "10.0.1.15:80" --> proxy
    style pod fill:#1e3a5f,stroke:#5b9bd5,color:#ffffff
```

---

### 3. Scaling out with more pods

Scaling out means running more pods of the same image, so the work is shared. You add pods, not containers inside a pod.

Imagine a sale doubles traffic to `MyWebApi`. One pod cannot keep up, so you want six pods instead of three. In practice you change the `replicas` number in a Deployment, and a later lesson covers that.

**Important:** Adding a second `MyWebApi` container to the same pod does not scale anything. Both containers would need different ports, and they would still share one node.

#### More pods on the same node

The node's job is to run as many pods as fit. One EC2 instance can run many pods. How many depends on its instance type:

| Limit | Why it matters |
|:---|:---|
| CPU and memory | Each pod reserves some. A node cannot give out more than it has. |
| IP addresses | Each pod uses one VPC IP address. The instance type sets how many the node can hold. |

#### More nodes when the first ones are full

When every node is full, Kubernetes cannot place new pods. They wait in the `Pending` state until more room appears.

#### Let's follow what happens when you scale from three pods to six

1. You ask for six `MyWebApi` pods. The control plane creates three new pod records.
2. The scheduler places two new pods on node 1, which still has room.
3. Node 1 is now full. The sixth pod has nowhere to go, so it waits as `Pending`.
4. EKS Auto Mode, or a node autoscaler you installed, sees the waiting pod and launches a new EC2 instance.
5. The new instance joins the cluster as node 2. The scheduler places the waiting pod there.
6. The pods are now spread across two nodes. Each one has its own IP address.

![Two worker nodes. The first runs two pods, 192.168.1.5 and 192.168.1.6. The second runs one pod, 192.168.1.54. Each pod holds one container on port 80](../images/26-pods-across-worker-nodes.png)

Every container in the picture listens on port 80, yet nothing clashes. Each pod has its own IP address, so `192.168.1.5:80` and `192.168.1.6:80` are different destinations.

**Important:** The port rule from section 2 applies only inside one pod. Separate pods, even on the same node, can all use the same port.

Sending traffic across all these pods is the job of a Service ([Lesson 25](25-pods-services-and-nodes.md#4-services)).

Manual and automatic scaling, and what the Horizontal Pod Autoscaler needs, are in the [Section 3 summary](README.md#stage-5-more-customers-arrive--scaling-your-application).

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "Kubernetes runs containers directly on nodes." | Every container runs inside a pod. The pod runs on a node. |
| "Each container in a pod gets its own IP address." | The pod has one IP address. Its containers share it and use different ports. |
| "To scale, add more containers to the pod." | Scale by running more pods. A pod is one unit that lives on one node. |
| "A pod can spread across two nodes." | A pod always runs whole on one node. |
| "A node can run unlimited pods if they are small." | The instance type also limits IP addresses, so a node can run out of addresses first. |
| "I pull the image when I deploy." | The worker node pulls it, using its own IAM role. |

---

### Test yourself

<details>
<summary>1. Put these in order, from smallest to largest: cluster, container, worker node, pod.</summary>

Container, pod, worker node, cluster. The container runs in a pod, the pod runs on a worker node, and the worker node is part of a cluster.

</details>

<details>
<summary>2. A pod holds nginx on port 80 and an API on port 8080. How does nginx reach the API?</summary>

At `localhost:8080`. Both containers share the pod's network, so the traffic never leaves the pod.

</details>

<details>
<summary>3. Why must two containers in one pod use different ports?</summary>

They share one IP address. The port is the only thing that tells a request which container it is for. Two programs cannot listen on the same port at one address.

</details>

<details>
<summary>4. You ask for ten pods, but two stay Pending. What is the likely cause, and the fix?</summary>

No worker node has enough CPU, memory, or IP addresses left. Add worker nodes, or let Auto Mode or a node autoscaler add them.

</details>

You should be able to explain these without looking:

- The path of an image from a registry to a running container in a pod.
- Why all containers in a pod share one IP address, and what that means for ports.
- What happens when you add pods and the worker nodes are full.

---

### Practical notes

#### Limits

- Each pod takes one IP address from the subnet. A small subnet can run out before the nodes run out of CPU.
- The instance type caps pods per node. With the default Amazon VPC CNI settings, a `t3.medium` holds at most 17 pods and an `m5.large` at most 29.

#### Security

- Keep your own images in private Amazon ECR repositories. The worker nodes' IAM role needs permission to pull from them.
- Pin images to a tag such as `nginx:1.27`, not `latest`. Otherwise a node may pull a different image than the one you tested.

#### Pitfalls

- Docker Hub limits how often anonymous users can pull. Busy clusters can hit this limit. Copy public images you rely on into Amazon ECR.
- A plain pod file creates a pod that nobody replaces if it fails. Use a Deployment for anything real.

---

## My notes / practice

- [ ] Without looking, draw a cluster with two worker nodes, and a pod with two containers on one of them. Label the pod's IP address and each container's port.
- [ ] Explain, out loud, why scaling means more pods and not more containers in a pod.
- [ ] On an Auto Mode cluster (see [Lesson 21](21-what-is-eks.md#my-notes--practice)), run a pod with a public image and look at its IP address.

  **Warning:** The cluster costs $0.10 per hour, and Auto Mode launches a billable EC2 instance for the pod. Delete everything the same day.

  ```powershell
  # Start one pod named web from the public nginx image on Docker Hub
  #   --image   the image to run
  #   --port    the port the container listens on
  kubectl run web --image=nginx:1.27 --port=80

  # Show the pod's status, its IP address, and its node
  #   -o wide   add the IP and NODE columns
  kubectl get pods -o wide

  # Show the pod's details and recent events, such as the image pull
  kubectl describe pod web
  ```

  Cleanup:

  ```powershell
  # Delete the pod. Auto Mode then removes the empty node.
  kubectl delete pod web

  # Confirm no pods are left
  kubectl get pods

  # Then delete the cluster as in Lesson 21's practice task
  eksctl delete cluster -f C:\eks-demo\demo-auto.yaml
  ```

---

| Previous | Course | Next |
|:---|:---:|---:|
| [← Pods, Services, and Nodes](25-pods-services-and-nodes.md) | [Course index](../README.md) | [Understanding Kubernetes Deployments →](27-understanding-kubernetes-deployments.md) |
