# Section 3 — Introduction to EKS: summary

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 3:** Introduction to EKS &nbsp;·&nbsp; **Covers:** Lessons 21 to 27 so far

| Previous | Course | Lessons |
|:---|:---:|---:|
| [← Section 2 summary](../02-ecs/README.md) | [Course index](../README.md) | [First lesson: What is EKS? →](21-what-is-eks.md) |

This section explains how Amazon EKS runs your application using Kubernetes.

We follow one application, `MyWebApi`, from the moment you build it until customers use it. At each point we say what you do, what Kubernetes does, and what AWS does.

The main idea is simple:

**You tell Kubernetes what you want. Kubernetes makes it happen and keeps your application running.**

---

## Learning goals

By the end of this section, you should understand:

1. **How containers, pods, worker nodes and clusters fit together.** See [Stage 3](#stage-3-kubernetes-decides-where-to-run-your-application).
2. **What the Control Plane does and when it makes decisions.** See [The whole process, step by step](#the-whole-process-step-by-step) and [When does the Control Plane make decisions?](#when-does-the-control-plane-make-decisions).
3. **What Deployments and ReplicaSets do.** They create copies of your application and keep the right number running. See [Stage 2](#stage-2-you-tell-kubernetes-what-to-run) and [Stage 6](#stage-6-something-goes-wrong--kubernetes-replaces-a-failed-pod).
4. **How scaling works** when more customers arrive. See [Stage 5](#stage-5-more-customers-arrive--scaling-your-application).
5. **How customers reach your application** through a LoadBalancer Service. See [Stage 4](#stage-4-customers-access-your-application).

At the end, you will find [each goal explained in your own words](#the-five-learning-goals--explained-in-your-own-words).

---

## Important words

| Word | What it means in plain English |
|:---|:---|
| Image | Your application packaged with everything it needs to run. It is a stored file, so nothing runs yet. Think of it as a recipe. |
| Container | One running copy of an image. Think of it as a dish cooked from the recipe. |
| Pod | A wrapper that Kubernetes puts around one or more containers. Kubernetes never runs a container on its own; it always runs a pod. Think of it as the plate the dish is served on. |
| Sidecar container | A helper container in the same pod as your application, such as one that sends your application's logs to a log service. It starts, stops and moves with your application's container. |
| Worker node | An EC2 instance (a computer in AWS) that runs your pods. |
| Cluster | The whole Kubernetes environment: the Control Plane and the worker nodes. |
| Control Plane | The management part of Kubernetes. It keeps track of what should be running and organises the work. AWS runs it for you in EKS. |
| API Server | The front door to the Control Plane. Every kubectl command goes through it. |
| etcd | The Control Plane's database. It remembers what you asked Kubernetes to run. |
| Deployment | Says which application image to use and how many copies you want. |
| ReplicaSet | Makes sure that number of pods exists. If a pod disappears, it creates a new one. |
| Scheduler | Decides which worker node (EC2 instance) runs each new pod. It looks for a node with enough free CPU and memory and the right operating system, then writes that node's name on the pod record. It does not start the pod. The Kubelet on that node starts it. |
| Kubelet | A small program on each worker node. It starts the pods given to its node and keeps them running. |
| Service | Gives your application one fixed address, even when pods come and go. |
| Load Balancer | Receives customer requests and sends each one to a running pod. |
| Namespace | A way to group resources inside a cluster, like folders. |

**Remember:** an image is stored, and a container is that image running. A container runs inside a pod. A pod runs on a worker node. Worker nodes are part of a cluster.

**Important:** People often say "pod" and "container" as if they meant the same thing, because a simple pod holds just one container. They are still different things. A pod can also hold helper containers, such as a sidecar container, next to your application's container. The container is your running application. The pod is the wrapper that Kubernetes schedules, starts and replaces, with all its containers together.

---

## The whole process, step by step

Imagine you want to run three copies of `MyWebApi` so it can handle customer requests.

### Part 1: Getting your application running

**Step 1: Build and store your application.** You build your application into a container image and upload it to Amazon ECR. Amazon ECR is a storage place for images, like a warehouse. Your application is not running yet.

**Step 2: Tell Kubernetes what you want.** You write a Kubernetes file called a Deployment. It says which image to use and that you want three copies.

**Step 3: Send your request to Kubernetes.**

```bash
kubectl apply -f deployment.yaml
```

This sends your Deployment to the Control Plane through the API Server. The API Server is the only front door: you, the Controller Manager, the Scheduler and every Kubelet all go through it. Before it accepts your file, it checks who you are, whether you are allowed to make this change, and whether the file is valid.

**Step 4: Kubernetes remembers your request.** The API Server saves your Deployment in etcd. Think of etcd as a notebook that says, "I want three copies of `MyWebApi` running." Kubernetes calls this your **desired state**: what you want the cluster to look like.

**Step 5: Kubernetes creates the pod records.** The Deployment creates a ReplicaSet. The ReplicaSet creates three pod records, one for each copy. A pod record is a description of one pod: which image to run and which port it uses. The API Server saves each pod record in etcd, next to your Deployment. No EC2 instance has been chosen yet, so `kubectl get pods` shows each pod as `Pending`. Kubernetes knows the pods must exist, but your application is not running yet.

**Step 6: The Scheduler chooses where each pod runs.** The Scheduler asks the API Server to tell it about every pod record that has no worker node written on it, and learns about three. The Scheduler never reads etcd itself; only the API Server does. For each one, it checks the worker nodes (EC2 instances) and picks one with enough free CPU and memory. It sends that node's name to the API Server, which writes it on the pod record in etcd. Two pods can be placed on the same node.

| Pod | EC2 instance chosen |
|:---|:---|
| Pod 1 | A |
| Pod 2 | B |
| Pod 3 | B |

**Step 7: The Kubelet starts your application.** The Kubelet on each EC2 instance asks the API Server to tell it about pod records that name its instance. The Kubelet on B finds two, and the Kubelet on A finds one. Each Kubelet tells the container runtime to download the image from Amazon ECR and start the container. The container runtime is the program on the EC2 instance that actually runs containers; on EKS it is containerd. Your `MyWebApi` application is now running inside each pod. Each Kubelet then reports the pod's status, `Running`, back to the API Server, which saves it in etcd. That saved status is what `kubectl get pods` shows you.

### Part 2: Letting customers in

**Step 8: You send a Service file.** You write `service.yaml` and run `kubectl apply -f service.yaml`. The file says two things. Its `selector` says "send traffic to pods labelled `app: my-web-api`". Its `type: LoadBalancer` says "give me an AWS load balancer". The API Server saves the Service in etcd, just like the Deployment.

**Step 9: Kubernetes makes a list of the matching pods.** A controller in the Control Plane looks for pod records with the label `app: my-web-api` that are running and ready. It writes each one's IP address and port 8080 into a list called an *EndpointSlice*. Each pod got its own IP address from the VPC when it started in Step 7, so the list has three entries, such as `10.0.2.15`, `10.0.3.21` and `10.0.3.22`.

**Step 10: AWS creates the load balancer and gives it the list.** The load balancer controller built into EKS Auto Mode sees the new Service through the API Server. It asks AWS to create a Network Load Balancer with a DNS address (a web address). Then it reads the EndpointSlice, and registers each pod's IP address and port 8080 as a target in the load balancer's target group.

**Step 11: Customers visit.** A customer opens the DNS address. The load balancer picks one target from its list and sends the request straight to that pod's IP address, on port 8080. The `MyWebApi` container inside the pod listens on port 8080, and it answers. Customers never need to know which pod or EC2 instance answered.

**Step 12: When pods change, the list changes.** A new or replacement pod gets a new IP address. The controller updates the EndpointSlice, and the load balancer controller updates the targets to match. Nobody edits the load balancer by hand.

#### How the load balancer finds the right pod, container and EC2 instance

| Question | Answer |
|:---|:---|
| Which pods? | The ones whose label matches the Service's `selector`, and that are ready. |
| Which EC2 instance? | The load balancer does not need to know. It sends to the pod's IP address, and the VPC delivers the request to the EC2 instance that holds that IP address. |
| Which container? | The one listening on the Service's `targetPort`, 8080, inside the pod. |

### Part 3: Keeping your application running

**Step 13: Kubernetes replaces lost pods.** If a pod stops, the ReplicaSet sees two pods instead of three. It creates a new pod record. The Scheduler picks an EC2 instance, and the Kubelet starts it. You do nothing.

### How the pieces work together

The ReplicaSet, Scheduler and Kubelet never call each other. Each one reads and updates the same pod records in etcd, always through the API Server, and each one has exactly one job. Each one also repeats the same three things for as long as the cluster runs: it watches the records, compares them with what should be true, and acts on any difference. That endless loop is why Kubernetes fixes problems without you.

| Component | Its one job | What it does not do |
|:---|:---|:---|
| ReplicaSet | Makes sure the right number of pods exist. It creates a pod record whenever one is missing. | It does not choose an EC2 instance. |
| Scheduler | Chooses which EC2 instance runs each new pod, and writes that choice on the pod record. | It does not create pods or start containers. |
| Kubelet | Starts the containers for the pods assigned to its EC2 instance, through the container runtime, and keeps them running. | It does not choose which pods it gets. |

#### The same flow in one picture

![What happens after kubectl apply: kubectl sends the request to the API Server, which saves it in etcd. The Controller Manager creates the pods, the Scheduler binds each pod to a worker node, and the Kubelet on that node asks the container runtime to pull the image and start the container. The CNI plugin gives the pod its IP address, and the Kubelet reports the pod's status back to the API Server.](../images/section3-kubectl-apply-flow.png)

*Source: [Kubernetes Architecture: What Actually Happens Between kubectl apply and a Running Pod](https://dev.to/bianca/kubernetes-architecture-what-actually-happens-between-kubectl-apply-and-a-running-pod-39nm) (dev.to).*

The numbers in the picture match the steps above.

| Number in the picture | What happens | Step above |
|:---:|:---|:---:|
| 1 | kubectl sends your file to the API Server. | 3 |
| 2 | The API Server saves your request in etcd. | 4 |
| 3 | The Controller Manager, where the Deployment and ReplicaSet do their work, creates the pod records. | 5 |
| 4 and 5 | The Scheduler picks a worker node for each pod and writes it on the pod record ("Bind Pod to Node"). | 6 |
| 6 and 7 | The Kubelet on that worker node tells the container runtime (containerd) to download the image and start the container. | 7 |
| 8 | The CNI plugin gives the pod its own IP address. CNI is the networking program on each worker node; on EKS it is the Amazon VPC CNI, so the address comes from your VPC. | 7 |
| 9 | The Kubelet reports the pod's status, such as `Running`, back to the API Server. | 7 |

**Important:** Arrows 4 and 5 are drawn as if the Controller Manager talks to the Scheduler, and the Scheduler talks to the Kubelet. In fact, each of them only talks to the API Server, as the table above says. The arrows show the order things happen in, not who calls whom.

The kube-proxy box at the bottom belongs to Part 2. It is the program on each worker node that passes Service traffic inside the cluster to a healthy pod.

#### When a step fails, where to look

Because each step has one owner, the status of a stuck pod tells you which step failed.

| What you see | Which step failed | Who to look at |
|:---|:---|:---|
| The pod stays `Pending`. | Step 6: no worker node was chosen. | The Scheduler found no EC2 instance with enough free CPU and memory. Check whether EKS Auto Mode is adding one, or whether the pod asks for too much. |
| The pod shows `ImagePullBackOff` or `ErrImagePull`. | Step 7: the image could not be downloaded. | The container runtime could not pull from Amazon ECR. Check the image address and tag in the Deployment, and that the worker node is allowed to read the repository. |
| The pod shows `CrashLoopBackOff`. | Step 7: the container starts and then stops. | Your application itself is failing. Run `kubectl logs <pod-name>` to read its output. |
| The pod is `Running`, but customers get no answer. | Steps 8 to 11: traffic does not reach the pod. | Check that the Service's `selector` matches the pod's label, that `targetPort` matches the port your application listens on, and that the pod is ready. |

---

## The whole process at a glance

| Stage | What you do | What happens | Who does what |
|:---:|:---|:---|:---|
| 1 | You upload your image. | The image is stored. Nothing runs yet. | Amazon ECR stores the image. |
| 2 | You send a Deployment. | Kubernetes records that you want three copies, and creates three pod records. | The API Server saves your request in etcd.<br>The Deployment creates a ReplicaSet.<br>The ReplicaSet creates the three pod records. |
| 3 | Nothing. Kubernetes does it for you. | Each pod is given an EC2 instance, and its container starts. | The Scheduler chooses an EC2 instance for each pod.<br>The Kubelet on that EC2 instance starts the container. |
| 4 | You create a Service. | AWS creates a load balancer, and customers get an address. | Kubernetes lists the pods that match the Service's label.<br>The load balancer controller in EKS Auto Mode creates the load balancer and registers those pods as targets. |
| 5 | Nothing, once you have set up an HPA with a minimum and a maximum. | More pods start. More EC2 instances may be added. | The HPA raises the number of copies when CPU use goes up.<br>The ReplicaSet creates the new pod records.<br>The Scheduler places them.<br>If no EC2 instance has room, EKS Auto Mode adds one.<br>The Kubelet starts the containers. |
| 6 | Nothing. Kubernetes does it for you. | A missing pod is replaced. | The ReplicaSet creates a new pod record.<br>The Scheduler places it.<br>The Kubelet starts it. |
| 7 | You release a new version. | Old pods are replaced with new ones, a few at a time. | The Deployment creates a new ReplicaSet for the new version.<br>The Scheduler places its pods, and the Kubelets start them.<br>The old pods are removed as the new ones become ready. |

---

## When does the Control Plane make decisions?

The Control Plane has four main parts.

| Control Plane part | What it does |
|:---|:---|
| API Server | The front door. It receives every request, including kubectl commands. |
| etcd | The database. It remembers what you asked for. |
| Controller Manager | Keeps checking that the cluster matches what you asked for. The ReplicaSet's work happens here. |
| Scheduler | Chooses the worker node for each new pod. |

### When does the Scheduler act?

The Scheduler acts only when a **new pod** needs a worker node. It does not act when a customer visits your website. The load balancer handles that.

| Situation | Does the Scheduler choose a worker node? | Why? |
|:---|:---|:---|
| You upload an image to Amazon ECR. | No. | Amazon ECR only stores the image. No pod record is created, so the Scheduler has nothing to place. |
| You create a Deployment asking for three pods. | Yes, for each of the three pods. | The ReplicaSet creates three pod records with no worker node written on them. Each one needs a place to run. |
| A customer visits your website. | No. | The pods are already running. The load balancer sends the request straight to one of them, and Kubernetes is not involved. |
| The HPA, or you, increase pods from three to six. | Yes, for the three new pods only. | The ReplicaSet creates three new pod records. The three pods already running keep their worker nodes, because the Scheduler never moves a running pod. |
| A pod disappears. | Yes, for its replacement. | The ReplicaSet sees one pod missing and creates a new pod record. That new record needs a worker node, which may be a different one from before. |
| You release a new version. | Yes, for each new pod. | The Deployment creates a new ReplicaSet for the new version, and it creates new pod records. The old pods are removed, not moved. |

### What about kubectl commands?

Ask one question: **does this command create new pods?** If yes, the Scheduler places them.

| kubectl command | What it does | Does the Scheduler act? |
|:---|:---|:---|
| `kubectl apply -f deployment.yaml` | Creates or updates a Deployment. | Yes, if new pods are needed. |
| `kubectl scale deployment/my-web-api --replicas=6` | Changes the number of pods to six. | Yes, for the extra pods. |
| `kubectl delete pod <name>` | Deletes a pod. | Yes, for its replacement. |
| `kubectl rollout undo deployment/my-web-api` | Goes back to the previous version. | Yes, for the new pods. |
| `kubectl get pods` | Lists your pods. | No. It only shows information. |
| `kubectl describe pod <name>` | Shows details about a pod. | No. It only shows information. |
| `kubectl apply -f service.yaml` | Creates or updates a Service. | No. It creates no pods. |

**Important:** Once a pod is placed on a worker node, the Scheduler does not move it.

---

### Stage 1: You build and upload your application image

1. You build `MyWebApi` on your computer.
2. You package it into a container image.
3. You upload the image to Amazon ECR.

**Important:** Amazon ECR only stores the image. It does not start your application. Nothing runs until you send a Deployment in Stage 2.

---

### Stage 2: You tell Kubernetes what to run

A **Deployment** tells Kubernetes three things:

- Which image to run.
- How many copies you want.
- How to roll out updates.

When you run `kubectl apply -f deployment.yaml`, Kubernetes saves your Deployment. The Deployment creates a ReplicaSet, and the ReplicaSet creates three pods.

Think of the Deployment as the manager and the ReplicaSet as the supervisor who keeps counting the copies.

#### How the Deployment says where to download the image

```yaml
containers:
  - name: my-web-api
    image: 123456789012.dkr.ecr.us-west-2.amazonaws.com/my-web-api:1.0
```

| Part of the address | What it means |
|:---|:---|
| `123456789012.dkr.ecr.us-west-2.amazonaws.com` | Where the image is stored: Amazon ECR in AWS account `123456789012`, in the Oregon Region (`us-west-2`). |
| `my-web-api` | The image name. |
| `1.0` | The version of the image, called the tag. |

If the address has no registry, such as `image: nginx:1.27`, Kubernetes downloads the image from Docker Hub.

The Kubelet on the worker node downloads the image when it starts the container.

#### Important things to remember

- **You never create the ReplicaSet yourself.** You create the Deployment, and Kubernetes creates and manages the ReplicaSet.
- **Labels connect the pieces.** A label is a tag on a resource, such as `app: my-web-api`. The Deployment's selector must match the label in its pod template. That is how the ReplicaSet knows which pods are its own.
- **A Namespace is like a folder.** You can keep your Deployment, Service and other resources in one Namespace. Deleting the Namespace deletes everything in it.

---

### Stage 3: Kubernetes decides where to run your application

Kubernetes has created three pods. Now: **which EC2 instance runs each pod?** This is the Scheduler's job.

Imagine your cluster has three EC2 instances.

| EC2 instance | Free space | Operating system | Can it run MyWebApi? |
|:---:|:---|:---|:---|
| A | None | Linux | No |
| B | Plenty | Linux | Yes |
| C | Plenty | Windows | No, if your application needs Linux. |

#### What happens

1. **The Scheduler chooses a worker node.** It picks B, because B has space and the right operating system. It writes "B" on the pod record.
2. **The Kubelet on B sees the new pod** assigned to its instance.
3. **The Kubelet starts the container.** It works with the container runtime to download the image and start it.
4. **The pod runs on B** and gets its own IP address.
5. **The same happens for the other two pods.**

![Your application is built into a Docker image, stored in Amazon ECR, and run as a pod on a worker node, which is an EC2 instance](../images/26-image-to-pod.png)

#### Important things to remember

- **The Scheduler does not create EC2 instances**, and it does not install Linux or Windows. It only chooses from instances that already joined the cluster.
- **If no EC2 instance fits, the pod waits.** Kubernetes marks it `Pending`. With EKS Auto Mode, AWS can add an EC2 instance, and then the pod is placed.
- **A pod can hold more than one container**, such as your application plus a sidecar container. Containers in the same pod share one IP address, so they must use different ports. The Scheduler places the whole pod on one worker node, so all its containers run on the same EC2 instance.

---

### Stage 4: Customers access your application

Your pods are running, but customers cannot reach them yet.

Every pod has its own IP address, but that address changes when a pod is replaced. Customers cannot keep up with that. A **Service** solves this. It gives your application one fixed address and finds the right pods by their label.

A Service of type `LoadBalancer` goes one step further. EKS asks AWS to create a load balancer, which gives customers a DNS address.

You do not create the load balancer in the AWS console. AWS creates it for you when you create the Service.

#### Which tool creates what?

| What you want to create | Tool you use |
|:---|:---|
| VPC and other AWS networking | CloudFormation, eksctl, or the AWS console |
| The EKS cluster | eksctl, CloudFormation, or the AWS console |
| Deployment | A Kubernetes YAML file and kubectl |
| Service | A Kubernetes YAML file and kubectl |
| AWS load balancer | Nobody, by hand. AWS creates it when the Service is created. |

#### Step 1: Write the Service file

Create `service.yaml` next to your Deployment file.

```yaml
# File: C:\eks-demo\service.yaml
apiVersion: v1
kind: Service                       # you are creating a Service
metadata:
  name: my-web-api                  # the Service's name
  annotations:
    # make the load balancer public (reachable from the internet)
    service.beta.kubernetes.io/aws-load-balancer-scheme: internet-facing
    # send traffic straight to each pod's IP address, not to the EC2 instance
    service.beta.kubernetes.io/aws-load-balancer-nlb-target-type: ip
spec:
  type: LoadBalancer                # ask AWS for a load balancer
  loadBalancerClass: eks.amazonaws.com/nlb   # in EKS Auto Mode: a Network Load Balancer
  selector:
    app: my-web-api                 # send traffic to pods with this label
  ports:
    - port: 80                      # the port customers connect to
      targetPort: 8080              # the port your application listens on in the pod
```

**Important:** The `selector` must match the label your Deployment gives its pods (`app: my-web-api`). If the labels do not match, the Service finds no pods.

#### Step 2: Send both files to Kubernetes

```powershell
kubectl apply -f C:\eks-demo\deployment.yaml   # creates or updates your Deployment
kubectl apply -f C:\eks-demo\service.yaml      # creates or updates your Service; AWS creates the load balancer
```

You can also put both in one file, `app.yaml`, separated by a line of three dashes (`---`), and run `kubectl apply -f app.yaml`.

#### Step 3: Find the address

```powershell
kubectl get service my-web-api
```

Once AWS has created the load balancer, the `EXTERNAL-IP` column shows its DNS address, such as `k8s-default-mywebapi-abc123.elb.us-west-2.amazonaws.com`. Customers use this address.

**Clean up:** `kubectl delete -f C:\eks-demo\service.yaml` deletes the Service, and AWS deletes the load balancer.

#### Important things to remember

- **The Control Plane does not handle customer requests.** Once pods run, the load balancer sends requests straight to them.
- **ClusterIP or LoadBalancer?** ClusterIP is the default type. It can be reached only from inside the cluster. LoadBalancer asks AWS for a load balancer that customers can reach.
- **Without the `internet-facing` line**, the load balancer may be internal, reachable only inside your VPC.
- **The `nlb-target-type` line decides where the load balancer sends traffic.** With `ip`, it sends straight to each pod's IP address. With `instance`, it sends to a port on each EC2 instance, and Kubernetes then passes the request on to a pod. Set it yourself rather than relying on a default.
- **Which load balancer you get depends on your setup.** In EKS Auto Mode, the `loadBalancerClass` line gives a Network Load Balancer. Do not assume every EKS setup does the same.
- **Warning:** Each LoadBalancer Service creates its own AWS load balancer, and AWS charges for it by the hour.

---

### Stage 5: More customers arrive — scaling your application

Traffic grows, and three pods are not enough. Running more pods is called **scaling**. You do not want to watch the traffic and change the number yourself, so you let the **Horizontal Pod Autoscaler (HPA)** do it.

The HPA works like an EC2 Auto Scaling group, with one difference: you set the minimum and the maximum, but not the desired number. The HPA works out the desired number from usage.

| Setting | EC2 Auto Scaling group | HPA |
|:---|:---|:---|
| Minimum | You set it, such as 3. | You set `minReplicas`, such as 3. |
| Maximum | You set it, such as 10. | You set `maxReplicas`, such as 10. |
| Desired | You set it, or a scaling policy changes it. | You do not set it. The HPA calculates it from usage and keeps changing it, between the minimum and the maximum. |

#### Step 1: Write the HPA file

```yaml
# File: C:\eks-demo\hpa.yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler          # you are creating an HPA
metadata:
  name: my-web-api
spec:
  scaleTargetRef:                      # which Deployment the HPA controls
    apiVersion: apps/v1
    kind: Deployment
    name: my-web-api
  minReplicas: 3                       # never fewer than 3 pods
  maxReplicas: 10                      # never more than 10 pods
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70       # aim to keep average CPU across the pods at 70%
```

```powershell
kubectl apply -f C:\eks-demo\hpa.yaml   # creates the HPA; from now on it sets the number of pods
kubectl get hpa my-web-api              # shows current CPU, the target, and the current number of pods
```

#### What happens

1. **The HPA checks usage**, every 15 seconds by default. It reads each pod's CPU use from the Metrics Server.
2. **The HPA works out how many pods are needed.** For example, three pods are running at 90% CPU, and the target is 70%. The HPA calculates 3 × 90 ÷ 70 = 3.9, and rounds up to 4.
3. **The HPA changes the Deployment's number of copies** from three to four. It never goes below 3 or above 10.
4. **The ReplicaSet sees three pods but wants four**, so it creates one more pod record.
5. **The Scheduler places the new pod** on an EC2 instance with space.
6. **If every EC2 instance is full**, the new pod waits as `Pending`. EKS Auto Mode adds an EC2 instance, and the Scheduler places the pod there.
7. **Customers reach the new pod.** It has the same label, so the Service finds it and the load balancer sends it requests.
8. **When traffic drops, the HPA lowers the number again**, but never below 3. It waits about 5 minutes before removing pods, so a short dip does not cause pods to stop and start over and over.

![Before: one copy on one EC2 instance. After: four copies spread across three EC2 instances, all behind the same Service](../images/section3-scaling.png)

*Source: [Kubernetes documentation](https://kubernetes.io/docs/tutorials/kubernetes-basics/scale/scale-intro/) (kubernetes.io), CC BY 4.0.*

#### HPA and EKS Auto Mode solve different problems

| Component | What it adds |
|:---|:---|
| HPA | More pods |
| EKS Auto Mode | More EC2 instances, when the existing ones are full |

#### Important things to remember

- **Scaling means more pods**, not more containers in one pod.
- **The HPA does not create EC2 instances.** EKS Auto Mode, or a tool such as Karpenter, adds them.
- **The HPA needs two things.** It needs the Metrics Server, which is not installed by default on EKS. It also needs CPU requests set on your containers, because "70% CPU" means 70% of what each container requested.
- **Scaling by hand is only for a quick test or an emergency.** Run `kubectl scale deployment/my-web-api --replicas=6`. If an HPA controls the Deployment, it soon changes the number back to what it calculates.

**Important:** Once an HPA controls a Deployment, remove the `replicas:` line from `deployment.yaml`. Otherwise, every `kubectl apply -f deployment.yaml` resets the number of pods to that line's value, and the HPA then has to scale up again.

---

### Stage 6: Something goes wrong — Kubernetes replaces a failed pod

EC2 instance A stops working, and the pod on it is lost. You asked for three pods, but only two are running.

#### What happens

1. **The ReplicaSet notices** that it has two pods instead of three.
2. **It creates a new pod record.**
3. **The Scheduler picks a working EC2 instance** for it, not the failed one.
4. **The Kubelet on that instance starts the pod.**
5. **You are back to three pods.** The Service sends traffic to the new pod once it is ready.

You did nothing. Kubernetes calls this **self-healing**.

#### Important things to remember

- **Deleting a pod does not stop your application.** If you run `kubectl delete pod my-web-api-12345`, the ReplicaSet creates a replacement. To stop the application, delete or scale down the Deployment.
- **If the Control Plane stops, your application keeps running.** Existing pods keep serving customers. But you cannot make changes, and lost pods are not replaced until the Control Plane is back.

---

### Stage 7: You release a new version of your application

You are running version 1.0 and want to release 1.1 without stopping your application. Kubernetes does this with a **rolling update**: it replaces old pods with new ones a few at a time.

#### What happens

1. **You change the image version** in your Deployment:

   ```yaml
   image: 123456789012.dkr.ecr.us-west-2.amazonaws.com/my-web-api:1.1
   ```

2. **You run `kubectl apply -f deployment.yaml`.** Kubernetes sees the new image.
3. **The Deployment creates a new ReplicaSet** for version 1.1. The Scheduler places its pods, and the Kubelets start them.
4. **When new pods are ready**, Kubernetes removes some old ones.
5. **This repeats** until every pod runs version 1.1.

If version 1.1 has a problem, go back to the previous version:

```bash
kubectl rollout undo deployment/my-web-api
```

**Important:** A rolling update helps avoid downtime, but does not guarantee it. Readiness checks, application health, and spare capacity all matter.

---

## The five learning goals — explained in your own words

**Goal 1: How do containers, pods, worker nodes and clusters fit together?**

"My application is packaged into a container image. When it runs, the container runs inside a pod. The pod runs on a worker node, which is an EC2 instance. The worker nodes and the Control Plane together make up the cluster."

**Goal 2: What does the Control Plane do?**

"The Control Plane is the management part of Kubernetes, and AWS runs it for me in EKS. It receives my requests, remembers what I want, and keeps checking that the cluster matches. The Scheduler, part of the Control Plane, chooses the EC2 instance for each new pod. The Control Plane does not handle customer requests."

**Goal 3: What is the difference between a Deployment and a ReplicaSet?**

"A Deployment says which image to run and how many copies I want. It creates a ReplicaSet, which keeps that number of pods running. If a pod disappears, the ReplicaSet creates a new one. The Deployment also handles updates to a new version."

**Goal 4: How does scaling work?**

"Scaling means changing the number of pods. I set a minimum, a maximum and a CPU target in a Horizontal Pod Autoscaler, and it works out the number of pods for me. Scaling by hand with kubectl is only for tests. The Scheduler places the new pods. If there is no room, EKS Auto Mode adds EC2 instances."

**Goal 5: How does a LoadBalancer Service help customers reach my application?**

"Pod IP addresses change when pods are replaced. A Service gives my application one fixed address. A LoadBalancer Service makes AWS create a load balancer with a DNS address. The load balancer sends each customer request to a running pod."

---

## Tools used in EKS

| Tool | What it manages | Example |
|:---|:---|:---|
| eksctl | The EKS cluster itself: creating and deleting it. | `eksctl get cluster` lists your EKS clusters. |
| kubectl | What runs inside the cluster: Deployments, Services, pods. | `kubectl get pods` lists your pods. |

For installation, see [Lesson 24 — Install kubectl and eksctl](24-install-kubectl-and-eksctl.md).

---

## Common misunderstandings

| Wrong idea | What really happens |
|:---|:---|
| "Uploading an image to Amazon ECR starts my application." | Amazon ECR only stores the image. Your application starts after you send a Deployment. |
| "The Scheduler chooses an EC2 instance for every customer request." | The Scheduler only places new pods. The load balancer handles customer requests. |
| "The Deployment says how many EC2 instances to create." | The Deployment says how many pods you want. |
| "A container is my packaged application." | That is the image. A container is the image running. |
| "A pod and a container are the same thing." | A container runs inside a pod. A pod can hold one or more containers. |
| "The ReplicaSet chooses the EC2 instance." | The ReplicaSet keeps the pod count. The Scheduler chooses the EC2 instance. |
| "The Scheduler keeps the right number of pods running." | That is the ReplicaSet's job. The Scheduler only places pods. |
| "The Scheduler starts the container." | The Kubelet on the chosen EC2 instance starts it. |
| "The Scheduler or the HPA creates EC2 instances." | Neither does. EKS Auto Mode or a tool such as Karpenter adds EC2 instances. |
| "Scaling means adding containers to one pod." | Scaling means adding pods. |
| "Deleting a pod stops my application." | The ReplicaSet creates a replacement. Delete the Deployment to stop it. |
| "The Control Plane handles customer traffic." | The load balancer sends customer traffic straight to the pods. |
| "Every Service creates an AWS load balancer." | Only a Service of type `LoadBalancer` does. |

---

## Lessons in this section

| Lesson | Topic | What it covers |
|:---:|:---|:---|
| 21 | [What is EKS?](21-what-is-eks.md) | The Control Plane, worker nodes, and how EKS works. |
| 22 | Install the AWS CLI | Notes not written yet. |
| 23 | EKS Basics | Notes not written yet. |
| 24 | [Install kubectl and eksctl](24-install-kubectl-and-eksctl.md) | The tools used to manage EKS and Kubernetes. |
| 25 | [Pods, Services, and Nodes](25-pods-services-and-nodes.md) | Pods, Services, and worker nodes. |
| 26 | [Understanding Kubernetes Pods](26-understanding-kubernetes-pods.md) | Pods and how they run. |
| 27 | [Understanding Kubernetes Deployments](27-understanding-kubernetes-deployments.md) | Deployments, ReplicaSets, and updates. |

---

| Previous | Course | Lessons |
|:---|:---:|---:|
| [← Section 2 summary](../02-ecs/README.md) | [Course index](../README.md) | [First lesson: What is EKS? →](21-what-is-eks.md) |
