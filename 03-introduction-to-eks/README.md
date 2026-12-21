# Section 3 — Introduction to EKS: summary

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 3:** Introduction to EKS &nbsp;·&nbsp; **Covers:** Lessons 21 to 27 so far

| Previous | Course | Lessons |
|:---|:---:|---:|
| [← Section 2 summary](../02-ecs/README.md) | [Course index](../README.md) | [First lesson: What is EKS? →](21-what-is-eks.md) |

This section explains how Amazon EKS runs your application using Kubernetes.

To make everything easier to understand, we will follow one application called `MyWebApi` from the moment you build it until customers start using it.

We will look at what you do, what Kubernetes does, what AWS does, and what each component is responsible for.

The main idea is simple:

**You tell Kubernetes what you want. Kubernetes works to make it happen and keeps your application running.**

---

## Learning goals

By the end of this section, you should understand:

1. **How containers, pods, worker nodes and clusters fit together.** See [Stage 3](#stage-3-kubernetes-decides-where-to-run-your-application).
2. **What the Control Plane does.** Understand how it manages your application and makes decisions. See [The whole process, step by step](#the-whole-process-step-by-step) and [When does the Control Plane make decisions?](#when-does-the-control-plane-make-decisions).
3. **What Deployments and ReplicaSets do.** Understand how Kubernetes creates application copies and makes sure the correct number stays running. See [Stage 2](#stage-2-you-tell-kubernetes-what-to-run) and [Stage 6](#stage-6-something-goes-wrong--kubernetes-replaces-a-failed-pod).
4. **How scaling works.** Understand what happens when more customers use your application and you need more copies. See [Stage 5](#stage-5-more-customers-arrive--scaling-your-application).
5. **How customers access your application.** Understand how a LoadBalancer Service gives customers a way to reach your application. See [Stage 4](#stage-4-customers-access-your-application).

At the end, you will find [simple explanations of all five goals](#the-five-learning-goals--explained-in-your-own-words) that you can practise saying out loud.

---

## Important words you need to understand

Before looking at the process, let's understand the main Kubernetes terms.

| Technical word | What it means in plain English |
|:---|:---|
| Container | Your application packaged with everything it needs to run. |
| Pod | The place where your container runs. Think of it as one running copy of your application. |
| Worker node | An EC2 instance (a computer in AWS) that runs your pods. |
| Cluster | The whole Kubernetes environment, including the Control Plane and worker nodes. |
| Control Plane | The management part of Kubernetes. It keeps track of what should be running and coordinates the work. AWS manages it for you when you use EKS. |
| API Server | The front door to the Control Plane. Kubernetes commands and requests go through it. |
| etcd | The Control Plane's database. It remembers what you have asked Kubernetes to run. |
| Deployment | Tells Kubernetes which application image to use and how many copies you want. |
| ReplicaSet | Makes sure the requested number of pods exists. If a pod disappears, it arranges for a replacement. |
| Scheduler | Decides which worker node should run a new pod. |
| Kubelet | A small program on each worker node that makes sure the assigned pods and their containers are running. |
| Service | Gives your application a stable way to be reached, even when individual pods change. |
| Load Balancer | Receives customer requests and sends them to available application copies. |
| Namespace | A way to organise resources inside a Kubernetes cluster, like using separate folders. |

**Remember the difference:** a container runs inside a pod. A pod runs on a worker node. Worker nodes are part of a cluster.

Think of it like this:

- **Container** = your application.
- **Pod** = the place where your application runs.
- **Worker node** = the computer running your pod.
- **Cluster** = the entire Kubernetes environment.

---

## The whole process, step by step

Let's follow `MyWebApi` from the beginning.

Imagine you want to run your application with three copies so that it can handle customer requests.

There are three main things to understand:

1. Getting your application ready.
2. Making your application available to customers.
3. Making sure your application continues running.

### Part 1: Getting your application running

**Step 1: Build and store your application.**

You build your application into a container image and upload it to Amazon ECR.

Amazon ECR is simply a storage location for container images. Think of it like a warehouse. It stores your application image until a computer needs to download it.

At this point, your application is not running.

**Step 2: Tell Kubernetes what you want.**

You create a Kubernetes file called a Deployment. Inside this file, you specify:

- Which application image to use.
- How many copies you want.

For example, you ask Kubernetes to run three copies of `MyWebApi`.

**Step 3: Send your request to Kubernetes.**

You use:

```bash
kubectl apply -f deployment.yaml
```

This sends your Deployment configuration to the Kubernetes Control Plane through the API Server.

**Step 4: Kubernetes remembers your request.**

The API Server receives your request and stores the desired configuration in etcd.

Think of etcd as a notebook. It remembers that you want three copies of `MyWebApi`.

Kubernetes calls this your **desired state**. Desired state simply means what you want your application environment to look like.

**Step 5: Kubernetes creates the pods.**

The Deployment creates a ReplicaSet. The ReplicaSet is responsible for making sure you have three pods.

It creates three pod records, representing the three copies you requested.

However, these pods have not been assigned to EC2 instances yet. They still need somewhere to run.

**Step 6: The Scheduler chooses where the pods should run.**

The Scheduler looks at the available worker nodes (EC2 instances). It checks which ones have enough resources and can run your application. It then chooses a suitable worker node for each new pod.

For example:

| Pod | EC2 instance chosen |
|:---|:---|
| Pod 1 | A |
| Pod 2 | B |
| Pod 3 | B |

The Scheduler records these decisions.

**Step 7: The Kubelet starts your application.**

Every worker node has a small program called the Kubelet.

The Kubelet checks which pods have been assigned to its EC2 instance. When it finds a new pod assigned to its instance, it makes sure the required container image is downloaded and the container starts.

For example, the Kubelet on EC2 instance B starts the two pods assigned to B.

Your application is now running.

### Part 2: Letting customers access your application

**Step 8: Create a LoadBalancer Service.**

Your pods are running, but customers still need a way to reach them.

You create a Kubernetes Service with the type `LoadBalancer`. AWS creates a load balancer for you and provides a DNS address.

**Step 9: Customers access your application.**

Customers open the load balancer's address. The load balancer sends their requests to available application pods.

Customers do not need to know which EC2 instance or pod is running their request.

### Part 3: Keeping your application running

**Step 10: Kubernetes replaces lost pods.**

Imagine one of your pods stops working.

The ReplicaSet notices that you now have only two pods instead of the three you requested. It arranges for another pod to be created.

The Scheduler chooses a worker node for the replacement, and the Kubelet starts it.

This happens automatically. You do not have to manually create another pod.

### The important thing to understand

The ReplicaSet, Scheduler and Kubelet each have different responsibilities.

They do not need to call each other directly to pass work around. They work through the Kubernetes API and the information stored in the cluster.

| Component | What it does |
|:---|:---|
| Amazon ECR | Stores your container image. |
| API Server | Receives requests from kubectl and other Kubernetes components. |
| etcd | Remembers the desired configuration and cluster state. |
| Deployment | Manages the desired application configuration and creates a ReplicaSet. |
| ReplicaSet | Makes sure the requested number of pods exists. |
| Scheduler | Chooses a worker node for each new pod that needs placement. |
| Kubelet | Makes sure the assigned pod and its containers are running on its worker node. |
| Load Balancer | Sends customer requests to available application copies. |

**Remember:** The Scheduler does not create pods, start containers or count how many copies should exist. It only chooses where new pods should run.

---

## The whole process at a glance

This table puts everything together.

| Stage | What you do | What happens | Who is responsible? |
|:---:|:---|:---|:---|
| 1 | Upload your image | Amazon ECR stores the image. Nothing is running yet. | Amazon ECR stores it. |
| 2 | Create and send a Deployment | Kubernetes records that you want three copies. | Control Plane and Deployment. |
| 3 | Nothing else | Pods are assigned to EC2 instances and started. | Scheduler chooses the instances; Kubelet starts the containers. |
| 4 | Create a Service | Customers get a way to reach your application. | Kubernetes and AWS create the Load Balancer. |
| 5 | Ask for more copies | More pods are created and started. Additional EC2 capacity may be needed. | ReplicaSet, Scheduler and EKS Auto Mode. |
| 6 | Nothing | Kubernetes notices a missing pod and replaces it. | ReplicaSet, Scheduler and Kubelet. |
| 7 | Release a new version | Old pods are gradually replaced with new pods. | Deployment, ReplicaSet, Scheduler and Kubelet. |

---

## When does the Control Plane make decisions?

The Control Plane is the management part of Kubernetes. It is responsible for keeping track of your application and coordinating what needs to happen.

It contains several components. Each has a different responsibility.

| Control Plane component | What it does in plain English |
|:---|:---|
| API Server | The front door. It receives Kubernetes requests, including commands sent using kubectl. |
| etcd | The database. It remembers what you asked Kubernetes to run and other cluster information. |
| Controller Manager | Runs controllers that constantly check whether the cluster is doing what you requested. |
| Scheduler | Chooses which worker node should run each new pod that needs placement. |

### Understanding the Scheduler

The Scheduler is an important component because it is easy to misunderstand its job.

Think about it this way: you have three EC2 instances and want to run three pods. The Scheduler needs to decide which EC2 instance should run each pod.

It does this when a new pod needs to be assigned to a worker node. It does not choose an EC2 instance every time a customer visits your website. The Load Balancer handles incoming customer requests.

| Situation | Does the Scheduler choose a worker node? |
|:---|:---|
| You upload an image to Amazon ECR. | No. Uploading an image does not start a pod. |
| You create a Deployment asking for three pods. | Yes. It places each new pod. |
| A customer visits your website. | No. The Load Balancer handles the request. |
| You increase the number of pods from three to six. | Yes. It places the additional pods. |
| A pod disappears and needs replacing. | Yes. It places the replacement pod. |
| You release a new application version. | Yes. It places the new pods. |

### What about kubectl commands?

You use kubectl to communicate with Kubernetes. However, not every kubectl command causes the Scheduler to do something.

The important question is: **does this command cause new pods to be created?** If it does, those new pods need to be assigned to worker nodes.

| kubectl command | What it does | Does the Scheduler act? |
|:---|:---|:---|
| `kubectl apply -f deployment.yaml` | Creates or updates a Deployment. | Yes, if new pods need placement. |
| `kubectl scale deployment/my-web-api --replicas=6` | Changes the desired number of pods to six. | Yes, for the additional pods. |
| `kubectl delete pod <name>` | Deletes a pod. | Yes, when its replacement needs placement. |
| `kubectl rollout undo deployment/my-web-api` | Reverts to the previous Deployment version. | Yes, for any new pods that need placement. |
| `kubectl get pods` | Shows your pods. | No. It only displays information. |
| `kubectl describe pod <name>` | Shows details about a pod. | No. It only displays information. |
| `kubectl apply -f service.yaml` | Creates or updates a Service. | No. It does not normally create application pods. |

**Important:** Once a pod has been assigned to a worker node, the Scheduler does not keep moving it around. The Scheduler is responsible for initial placement, not customer traffic or ongoing pod management.

---

### Stage 1: You build and upload your application image

Let's start with your application, `MyWebApi`. Before Kubernetes can run your application, you need to package it into a container image.

#### What happens?

1. You build `MyWebApi` on your computer.
2. You package it into a container image.
3. You upload that image to Amazon ECR.

Amazon ECR is AWS's container image storage service. Think of it as a warehouse where you keep application images until a computer needs them.

**Important:** Amazon ECR only stores the image. It does not start your application.

At this point:

- Your image is stored in Amazon ECR.
- Kubernetes has not been asked to run it.
- No application pods have been created.

You will tell Kubernetes to run the application in the next stage.

---

### Stage 2: You tell Kubernetes what to run

Now that your image is stored in Amazon ECR, you need to tell Kubernetes to run it. You do this using a Kubernetes resource called a Deployment.

#### What is a Deployment?

A Deployment tells Kubernetes:

- Which application image to run.
- How many copies you want.
- How to manage updates to your application.

For example, you want three copies of `MyWebApi`.

#### What happens when you apply the Deployment?

1. You create a Deployment YAML file.
2. You run `kubectl apply -f deployment.yaml`.
3. kubectl sends the Deployment to the Kubernetes API Server.
4. The Control Plane records what you want in etcd.
5. The Deployment creates a ReplicaSet.
6. The ReplicaSet creates three pods.

Let's understand the difference between the Deployment and ReplicaSet.

- The **Deployment** is responsible for managing the application configuration.
- The **ReplicaSet** is responsible for making sure the requested number of pods exists.

Think of the Deployment as the manager and the ReplicaSet as the supervisor who checks the number of application copies.

#### What does the Deployment actually look like?

Here is an example of a container image address inside a Deployment:

```yaml
containers:
  - name: my-web-api
    image: 123456789012.dkr.ecr.us-west-2.amazonaws.com/my-web-api:1.0
```

The `image` line tells Kubernetes where the image is stored and which image version to use. Let's break it down:

| Part of the address | What it means |
|:---|:---|
| `123456789012.dkr.ecr.us-west-2.amazonaws.com` | Where the image is stored. This is an Amazon ECR address in AWS account `123456789012`, in the Oregon region (`us-west-2`). |
| `my-web-api` | The name of the image. |
| `1.0` | The version of the image, also called the tag. |

#### What if the image address does not mention Amazon ECR?

For example:

```yaml
image: nginx:1.27
```

Here, you have not specified a private registry address. Kubernetes will normally look for this image in Docker Hub.

The Kubelet on the worker node downloads the image from the specified registry when it needs to start the container.

#### Important things to remember

**1. You do not manually create the ReplicaSet.** You create the Deployment. Kubernetes creates and manages the ReplicaSet for you.

**2. How does the ReplicaSet know which pods belong to it?** Kubernetes uses something called a label. A label is simply a tag attached to a Kubernetes resource. For example:

```yaml
app: my-web-api
```

The Deployment uses labels to identify which pods belong to the application. The selector in the Deployment must match the labels in the pod template.

**3. What is a Namespace?** A Namespace is a way of organising resources inside a Kubernetes cluster. Think of it as a folder. You can put your Deployment, Service and other application resources inside the same Namespace to keep them organised. Deleting a Namespace also deletes the resources inside it.

---

### Stage 3: Kubernetes decides where to run your application

Now Kubernetes has created your three pods. But there is one question: **which EC2 instances should run these pods?**

This is where the Scheduler comes in.

#### First, understand the situation

Imagine your EKS cluster has three EC2 instances.

| EC2 instance | Available resources | Operating system | Can it run MyWebApi? |
|:---:|:---|:---|:---|
| A | No free space | Linux | No |
| B | Plenty of free space | Linux | Yes |
| C | Plenty of free space | Windows | No, assuming your application requires Linux. |

The Scheduler looks at the available worker nodes and decides where each pod should run. It checks things such as available resources and whether the node meets the pod's requirements.

#### What happens next?

1. **The Scheduler chooses a worker node.** In our example, it chooses B because B has enough resources and can run the application. It records that the pod should run on B.
2. **The Kubelet notices the new assignment.** Every EC2 worker node has a Kubelet running on it. The Kubelet on B checks which pods have been assigned to its instance, and finds the new `MyWebApi` pod.
3. **The Kubelet makes sure the container starts.** The Kubelet works with the container runtime to download the required image and start the container.
4. **The pod runs.** The container runs inside the pod on EC2 instance B. The pod also receives its own IP address.
5. **The same process happens for the remaining pods.** The Scheduler chooses suitable worker nodes for the other two pods. The Kubelets on those worker nodes make sure the containers start.

#### Understanding the relationship

![Your application is built into a Docker image, stored in Amazon ECR, and run as a pod on a worker node, which is an EC2 instance](../images/26-image-to-pod.png)

The relationship is:

1. You build your application into an image.
2. You store the image in Amazon ECR.
3. Kubernetes creates a pod.
4. The Scheduler chooses a worker node.
5. The Kubelet makes sure the container starts inside the pod.

#### Important things to remember

The Scheduler does not create EC2 instances. It only chooses from the worker nodes that are available.

It also does not install Linux or Windows on your EC2 instances. Those instances must already exist and be configured to join the cluster.

**What if there is no suitable EC2 instance?** The pod cannot start yet. Kubernetes marks it as `Pending`. If you are using EKS Auto Mode, AWS can arrange additional compute capacity when needed. Once suitable capacity becomes available, the pod can be scheduled.

**Can one pod contain more than one container?** Yes. A pod can contain one or more containers. However, containers inside the same pod share the pod's network identity and IP address. They communicate with each other using different ports.

---

### Stage 4: Customers access your application

Your application is now running. However, customers still need a way to access it.

There is a problem. Every pod has its own IP address, but pod IP addresses can change when pods are replaced. You do not want customers to keep learning a new IP address every time Kubernetes replaces a pod.

This is why Kubernetes provides something called a Service.

#### What is a Service?

A Service provides a stable way to reach your application. Instead of customers connecting directly to individual pods, they connect through the Service.

The Service uses labels to identify which pods belong to your application.

#### What is a LoadBalancer Service?

Kubernetes supports different types of Services. One of them is called `LoadBalancer`. When you create a Service of type `LoadBalancer` in EKS, Kubernetes asks AWS to provision a load balancer. The load balancer provides an address customers can use.

The process is:

1. You create a LoadBalancer Service.
2. EKS asks AWS for a load balancer.
3. AWS creates the load balancer.
4. The load balancer receives customer requests.
5. Requests are sent to available pods belonging to your application.

#### How do you create the Service?

You create the Service using a Kubernetes YAML file. You then send the file to Kubernetes using kubectl.

You do not need to create the load balancer manually in the AWS console. AWS creates it for you when the Service is created.

#### Which tool do you use?

It is important to understand the difference between creating AWS infrastructure and creating Kubernetes resources.

| What you want to create | Tool you use |
|:---|:---|
| VPC and other AWS networking resources | CloudFormation, eksctl or AWS console |
| EKS cluster itself | eksctl, CloudFormation or AWS console |
| Deployment | Kubernetes YAML file and kubectl |
| Service | Kubernetes YAML file and kubectl |
| AWS load balancer | Created by AWS when the LoadBalancer Service is created |

#### Step 1: Create the Service YAML file

Create a file called `service.yaml` next to your Deployment file.

```yaml
# File: C:\eks-demo\service.yaml
apiVersion: v1
kind: Service
metadata:
  name: my-web-api
  annotations:
    # Ask AWS to create a publicly accessible load balancer
    service.beta.kubernetes.io/aws-load-balancer-scheme: internet-facing
spec:
  type: LoadBalancer
  # In EKS Auto Mode, ask for a Network Load Balancer
  loadBalancerClass: eks.amazonaws.com/nlb
  selector:
    app: my-web-api
  ports:
    - port: 80
      targetPort: 8080
```

Let's understand what each part means.

| YAML setting | What it means |
|:---|:---|
| `kind: Service` | You are creating a Kubernetes Service. |
| `name: my-web-api` | The name of your Service. |
| `type: LoadBalancer` | You want AWS to provision a load balancer. |
| `loadBalancerClass: eks.amazonaws.com/nlb` | In EKS Auto Mode, AWS creates a Network Load Balancer (NLB). |
| `selector: app: my-web-api` | Send traffic to pods with this label. |
| `port: 80` | The port customers connect to on the Service. |
| `targetPort: 8080` | The port your application listens on inside the pod. |
| `internet-facing` | Requests a publicly accessible AWS load balancer. |

The most important part is the selector. Remember that your Deployment gives your pods a label, for example `app: my-web-api`. The Service uses the same label to find the correct pods.

This is how the Service knows which application copies should receive customer requests. If the labels do not match, the Service will not find the intended pods.

#### Step 2: Send both files to Kubernetes

You can now apply both files.

```powershell
kubectl apply -f C:\eks-demo\deployment.yaml   # creates or updates your Deployment
kubectl apply -f C:\eks-demo\service.yaml      # creates or updates your Service
```

AWS then provisions the load balancer for the Service.

#### Step 3: Find the load balancer address

Run:

```powershell
kubectl get service my-web-api
```

Kubernetes displays information about your Service. After AWS has provisioned the load balancer, the `EXTERNAL-IP` column shows its DNS address. For example:

```text
k8s-default-mywebapi-abc123.elb.us-west-2.amazonaws.com
```

This is the address customers can use to reach your application. On EKS, this is normally a DNS name rather than one fixed IP address.

#### Can you put both files together?

Yes. You can put the Deployment and Service in one YAML file. Separate them with a line of three dashes (`---`). You can then apply both resources using one command:

```powershell
kubectl apply -f app.yaml
```

#### How do you delete the Service?

Run:

```powershell
kubectl delete -f C:\eks-demo\service.yaml
```

This deletes the Kubernetes Service. AWS then removes the load balancer associated with it.

#### Important things to remember

**1. Does the Control Plane handle customer requests?** No. The Control Plane manages the Kubernetes environment. Once the pods are running, customer traffic is handled by the load balancer and the application networking.

**2. What is the difference between ClusterIP and LoadBalancer?**

| Service type | What it means |
|:---|:---|
| ClusterIP | Provides an address that can normally only be reached from inside the cluster. It is the default. |
| LoadBalancer | Asks AWS for a load balancer that customers can reach. |

**3. Does every LoadBalancer Service create a load balancer?** Normally, yes. **Warning:** Each one is a separate AWS load balancer, and AWS charges for it by the hour. Understand the cost before creating several Services.

**4. Is the load balancer always public?** No. The example above requests an internet-facing load balancer. Without that setting, the load balancer may be internal and only reachable within your VPC.

**5. Which AWS load balancer gets created?** It depends on your EKS setup. In EKS Auto Mode, the `loadBalancerClass` line above gives you a Network Load Balancer. Do not assume every LoadBalancer Service creates an NLB in every EKS setup.

---

### Stage 5: More customers arrive — scaling your application

Imagine your application is working well. You originally started with three pods.

Now more customers are visiting your website, and your application needs additional capacity. You decide to increase the number of pods from three to six. This is called **scaling**.

#### What happens when you scale?

1. **Ask Kubernetes for more pods.** You change the desired number of pods from three to six. You can do this manually using kubectl, or Kubernetes can do it automatically using the Horizontal Pod Autoscaler (HPA).
2. **The ReplicaSet notices the change.** The ReplicaSet currently sees three pods, but the desired number is now six. It creates three additional pods.
3. **The Scheduler chooses worker nodes.** The three new pods need somewhere to run. The Scheduler checks the available EC2 instances and chooses suitable worker nodes.
4. **What if there is not enough EC2 capacity?** Imagine all your EC2 instances are already full. The new pods cannot start yet, so they stay `Pending`. If EKS Auto Mode is turned on, it can add EC2 capacity. The Scheduler can then place the waiting pods on the new worker nodes.
5. **The new pods become available to customers.** The new pods have the same application label as the original pods. The Service recognises them, and the load balancer can now send requests to the additional application copies.

![Before: one copy on one EC2 instance. After: four copies spread across three EC2 instances, all behind the same Service](../images/section3-scaling.png)

*Source: [Kubernetes documentation](https://kubernetes.io/docs/tutorials/kubernetes-basics/scale/scale-intro/) (kubernetes.io), CC BY 4.0.*

#### What is the Horizontal Pod Autoscaler?

The Horizontal Pod Autoscaler is usually called the HPA. It automatically changes the number of pods based on conditions such as CPU or memory usage, depending on how you configure it.

For example:

1. Your application starts with three pods.
2. Customer traffic increases.
3. CPU usage increases.
4. The HPA notices that the application needs more capacity.
5. The HPA increases the desired number of pods.

You do not have to manually run the scale command every time.

#### What is the difference between HPA and EKS Auto Mode?

This is an important distinction. They solve two different problems.

| Component | What it adds | Its responsibility |
|:---|:---|:---|
| HPA | More pods | Increases or decreases the number of application copies. |
| EKS Auto Mode | More EC2 capacity when needed | Provides the worker node capacity required to run pods. |

Think about it this way: the HPA asks for more application copies. EKS Auto Mode provides additional computers when the existing computers do not have enough resources.

#### Important things to remember

**1. Scaling means running more pods.** You do not normally scale an application by adding more containers to one pod. You increase the number of pods.

**2. HPA does not create EC2 instances.** It changes the desired number of pods. EKS Auto Mode or another node provisioning tool, such as Karpenter, can provide additional EC2 capacity.

**3. What does HPA need to work?** For a basic CPU-based HPA setup, you need:

- The Metrics Server, which provides resource usage information that HPA can use. It is not installed by default on EKS.
- CPU resource requests configured for the containers.

**4. How do you manually scale your application?** Use:

```bash
kubectl scale deployment/my-web-api --replicas=6
```

This tells Kubernetes that you want six pods.

**Important:** This changes the live Kubernetes configuration. If your original YAML file still says three replicas and you apply it again, Kubernetes will change the desired number back to three. That is why it is important to keep your configuration files up to date.

---

### Stage 6: Something goes wrong — Kubernetes replaces a failed pod

Now imagine that one of your EC2 instances stops working, and one of your application pods is lost. You originally requested three pods, but now only two are running.

This is where Kubernetes' self-healing behaviour becomes useful.

#### What happens next?

1. **A pod disappears.** EC2 instance A stops working, and the application pod on it is lost.
2. **Kubernetes notices that something is missing.** The ReplicaSet is responsible for making sure the correct number of pods exists. It sees that you wanted three pods, but only two are running.
3. **A replacement pod is created.** The ReplicaSet arranges for another pod to be created.
4. **The Scheduler chooses another worker node.** The new pod needs somewhere to run. The Scheduler looks for a suitable worker node and chooses one. It does not choose the failed instance, because that instance is no longer available.
5. **The Kubelet starts the replacement.** The Kubelet on the chosen worker node makes sure the container starts.
6. **The application returns to its desired state.** You are back to three application copies. The Service can send traffic to the new pod once it is ready.

You did not have to manually create the replacement.

#### What if you delete a pod yourself?

The same process happens. For example:

```bash
kubectl delete pod my-web-api-12345
```

If that pod is managed by your Deployment's ReplicaSet, Kubernetes creates a replacement to keep the requested number.

**Remember:** Deleting one pod does not stop your application. To stop the Deployment and its pods, you need to delete or scale down the Deployment.

#### What if the Control Plane itself stops working?

This is another important point. The Control Plane manages the cluster, but your running application containers are on the worker nodes.

If the Control Plane becomes unavailable:

- Existing containers can continue running.
- Existing customer traffic may continue flowing.
- New Kubernetes management operations, such as `kubectl apply`, may not work.
- Kubernetes cannot coordinate new changes or replacements until the Control Plane is available again.

This shows why the Control Plane and worker nodes have different responsibilities.

---

### Stage 7: You release a new version of your application

Your application is running version 1.0. You have made some improvements and created version 1.1.

Now you want Kubernetes to replace the old version with the new version. You do not want to stop the entire application while doing this. Kubernetes provides a feature called a **rolling update**.

#### What is a rolling update?

A rolling update means Kubernetes gradually replaces old application pods with new ones. Instead of stopping every old pod at once, it updates the application a few pods at a time. This helps keep the application available during the update.

#### What happens?

1. **Change the image version.** Your Deployment currently uses version 1.0. You change the image reference to version 1.1:

   ```yaml
   image: 123456789012.dkr.ecr.us-west-2.amazonaws.com/my-web-api:1.1
   ```

2. **Apply the updated Deployment.** Run `kubectl apply -f deployment.yaml`. Kubernetes notices that the application image has changed.
3. **Kubernetes creates new pods.** The Deployment manages the update by creating a new ReplicaSet for the new version. The Scheduler chooses worker nodes for the new pods, and the Kubelets start the new containers.
4. **Kubernetes waits for the new pods to become ready.** Once the new pods are ready to handle traffic, Kubernetes gradually removes old pods.
5. **The process continues.** Kubernetes keeps replacing old pods with new ones until the application is running version 1.1.

#### What if the new version has a problem?

You can roll back to the previous Deployment revision. Run:

```bash
kubectl rollout undo deployment/my-web-api
```

Kubernetes then returns the Deployment to its previous configuration.

**Important:** Rolling updates help avoid downtime, but they do not guarantee that your application will always stay available. Readiness checks, application health and available capacity all matter.

---

## The five learning goals — explained in your own words

These are the five main things you should be able to explain after completing this section. You can use these explanations when revising or preparing for technical interviews.

**Goal 1: How do containers, pods, worker nodes and clusters fit together?**

"My application is packaged into a container image. When Kubernetes runs my application, the container runs inside a pod. The pod runs on a worker node, which is an EC2 instance. All the worker nodes and the Control Plane together make up the Kubernetes cluster."

**Goal 2: What does the Control Plane do?**

"The Control Plane is the management part of Kubernetes. AWS manages the Control Plane for me when I use EKS. It receives my Kubernetes requests, remembers what I want and coordinates the work. The Controller Manager runs controllers that check whether the cluster matches the desired state. The Scheduler chooses which EC2 instance should run each new pod. The Control Plane does not handle normal customer requests to my application."

**Goal 3: What is the difference between a Deployment and a ReplicaSet?**

"A Deployment tells Kubernetes which application image to run and how many copies I want. The Deployment creates a ReplicaSet. The ReplicaSet makes sure the correct number of pods exists. If a pod disappears, the ReplicaSet arranges for another one to be created. The Deployment also manages application updates, such as replacing the old version with a new version."

**Goal 4: How does scaling work?**

"Scaling means increasing or decreasing the number of application pods. I can do this manually using kubectl or automatically using the Horizontal Pod Autoscaler. The Scheduler decides which worker nodes should run the new pods. If there is not enough EC2 capacity, EKS Auto Mode or another node provisioning tool can add worker nodes."

**Goal 5: How does a LoadBalancer Service help customers access my application?**

"My pods have their own IP addresses, but those addresses can change when pods are replaced. A Service provides a stable way to reach my application. When I create a Service of type LoadBalancer, AWS provisions a load balancer. The load balancer provides a DNS address that customers can use. It sends customer requests to available pods running my application."

---

## Tools used in EKS

There are two important tools introduced in this section.

| Tool | What it does | When you use it |
|:---|:---|:---|
| kubectl | Communicates with your Kubernetes cluster. | When you create Deployments and Services, scale pods, or inspect your application. |
| eksctl | Helps you create and manage Amazon EKS clusters. | When you create or delete an EKS cluster and manage related AWS resources. |

Think of it this way:

- **eksctl** helps you manage the EKS cluster itself.
- **kubectl** helps you manage the applications and resources running inside Kubernetes.

For example:

```bash
kubectl get pods       # shows the pods running in Kubernetes
kubectl get services   # shows the Kubernetes Services
eksctl get cluster     # shows the EKS clusters in your account and Region
```

For installation instructions, see [Lesson 24 — Install kubectl and eksctl](24-install-kubectl-and-eksctl.md).

---

## Common misunderstandings

These are some of the most common things that can cause confusion when learning EKS.

| Incorrect understanding | What actually happens |
|:---|:---|
| "Uploading an image to Amazon ECR starts my application." | Amazon ECR only stores the image. Kubernetes starts the application after you create a Deployment. |
| "The Scheduler chooses an EC2 instance for every customer request." | The Scheduler places new pods. The Load Balancer handles customer requests. |
| "The Deployment tells Kubernetes how many EC2 instances to create." | The Deployment tells Kubernetes how many application pods you want. |
| "A pod and a container are the same thing." | A container runs inside a pod. A pod can contain one or more containers. |
| "The ReplicaSet chooses which EC2 instance runs a pod." | The ReplicaSet maintains the number of pods. The Scheduler chooses the worker node. |
| "The Scheduler keeps the correct number of pods running." | The ReplicaSet maintains the number of pods. The Scheduler only handles placement. |
| "The Scheduler starts the container." | The Kubelet on the selected worker node makes sure the container starts. |
| "The Scheduler creates EC2 instances." | The Scheduler only chooses existing worker nodes. EKS Auto Mode or another provisioning tool can add EC2 capacity. |
| "Scaling means adding more containers to one pod." | Normally, you scale by increasing the number of pods. |
| "The HPA creates more EC2 instances." | The HPA increases the number of pods. A node provisioning tool provides additional EC2 capacity when needed. |
| "Deleting a pod stops my application." | If a Deployment manages that pod, Kubernetes creates a replacement. |
| "The Control Plane handles customer traffic." | The Load Balancer and application networking handle customer traffic. |
| "A Service is the same thing as a Load Balancer." | A Service is a Kubernetes resource. A LoadBalancer Service asks AWS for a load balancer. |
| "Every Service creates an AWS load balancer." | Only a Service of type LoadBalancer requests one. |

---

## Lessons in this section

| Lesson | Topic | What it covers |
|:---:|:---|:---|
| 21 | [What is EKS?](21-what-is-eks.md) | Control Plane, worker nodes and how EKS works. |
| 22 | Install the AWS CLI | Notes not written yet. |
| 23 | EKS Basics | Notes not written yet. |
| 24 | [Install kubectl and eksctl](24-install-kubectl-and-eksctl.md) | Tools used to manage EKS and Kubernetes. |
| 25 | [Pods, Services, and Nodes](25-pods-services-and-nodes.md) | Understanding pods, Services and worker nodes. |
| 26 | [Understanding Kubernetes Pods](26-understanding-kubernetes-pods.md) | Understanding pods and how they run. |
| 27 | [Understanding Kubernetes Deployments](27-understanding-kubernetes-deployments.md) | Deployments, ReplicaSets and application updates. |

---

## Final thing to remember

If you remember just one thing from this entire section, remember how the components work together:

1. **Amazon ECR** stores your application image.
2. **Deployment** tells Kubernetes what application to run and how many copies you want.
3. **ReplicaSet** makes sure the requested number of pods exists.
4. **Scheduler** chooses which EC2 instance should run each new pod.
5. **Kubelet** makes sure the application container starts on that EC2 instance.
6. **Service** provides a stable way to reach your application.
7. **Load Balancer** directs customer requests to available application copies.
8. **HPA and EKS Auto Mode** help your application scale when more capacity is needed.

The most important idea behind EKS is this:

**You tell Kubernetes what you want your application to look like. Kubernetes continuously works to make the actual environment match what you requested.**

---

| Previous | Course | Lessons |
|:---|:---:|---:|
| [← Section 2 summary](../02-ecs/README.md) | [Course index](../README.md) | [First lesson: What is EKS? →](21-what-is-eks.md) |
