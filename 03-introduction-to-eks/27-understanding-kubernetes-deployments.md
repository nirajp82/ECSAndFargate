# Lesson 27 — Understanding Kubernetes Deployments

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 3:** Introduction to EKS &nbsp;·&nbsp; **Completed:** December 20, 2026

| Previous | Course | Next |
|:---|:---:|---:|
| [← Understanding Kubernetes Pods](26-understanding-kubernetes-pods.md) | [Course index](../README.md) | Lesson 28 (notes not written yet) |

---

**On this page**

| Section | What it covers |
|:---|:---|
| [Revision summary](#revision-summary) | The whole lesson on one screen |
| [Words to know](#words-to-know) | Every term, in plain words |
| [1. Deployment, ReplicaSet, and pods](#1-deployment-replicaset-and-pods) | Who keeps your pods running, and who manages whom |
| [2. Labels tie it all together](#2-labels-tie-it-all-together) | The Deployment file, what must match, and what happens to a stray pod |
| [3. Namespaces](#3-namespaces) | Grouping related objects, and deleting them in one step |
| [4. Putting it together](#4-putting-it-together) | The whole chain inside one namespace |
| [Common mix-ups](#common-mix-ups) | Wrong ideas beginners often have |
| [Test yourself](#test-yourself) | Four quiz questions |
| [Practical notes](#practical-notes) | Defaults, safety, and pitfalls |
| [My notes / practice](#my-notes--practice) | Hands-on tasks and cleanup |

---

### Revision summary

#### Who manages whom

| Object | Its job | Created by |
|:---|:---|:---|
| Deployment | Holds the desired state, and rolls out new versions | You, with a YAML file |
| ReplicaSet | Keeps exactly the right number of pods running | The Deployment |
| Pod | Runs the container | The ReplicaSet |

You write only the Deployment. Kubernetes creates the ReplicaSet and the pods from it.

#### What each one does when something is deleted

| You delete | What happens next |
|:---|:---|
| A pod | The ReplicaSet sees one pod too few and starts a new one. |
| The ReplicaSet | Its pods are deleted too. The Deployment creates a new ReplicaSet, which starts new pods. |
| The Deployment | Its ReplicaSet and pods are deleted. Nothing brings them back. |
| The namespace | Everything inside it is deleted: Deployments, ReplicaSets, pods, and Services. |

#### Labels and selectors

- A *label* is a name and value on an object, such as `app.kubernetes.io/name: app-2048`.
- A *selector* is a rule that picks objects by label.
- In a Deployment, `spec.selector.matchLabels` must match `spec.template.metadata.labels`.
- A ReplicaSet counts every pod whose labels match its selector, even a pod you created by hand. If that makes too many, it deletes the extra pod.

#### Namespaces

- A namespace is a named group of objects inside one cluster, such as `game-2048`.
- Names must be unique inside a namespace, but two namespaces can each have a `web` Deployment.
- Every cluster starts with `default`, `kube-system`, `kube-public`, and `kube-node-lease`.
- `kubectl delete namespace game-2048` deletes everything in that namespace. Nodes are not in any namespace, so they stay.

#### Key takeaways

- **A teammate deletes a crashing pod, and a new one appears at once.** The ReplicaSet replaced it. To stop the app, delete the Deployment.
- **A developer starts a test pod by hand. Seconds later, it disappears.** Its labels matched a ReplicaSet that already had enough pods, so the ReplicaSet deleted it. Give test pods different labels.
- **A team wants to remove a demo app and everything with it.** Put all its objects in one namespace, then delete the namespace.

---

### Words to know

| Term | Plain meaning |
|:---|:---|
| Pod | One or more containers that run together on one node ([Lesson 26](26-understanding-kubernetes-pods.md)). |
| Replica | One copy of a pod. Five replicas means five identical pods. |
| Desired state | What you asked for, such as "five pods". Kubernetes keeps making reality match it. |
| Deployment | An object that says which image to run and how many pods to keep, and rolls out new versions. |
| ReplicaSet | An object that keeps a set number of identical pods running. A Deployment creates it for you. |
| Manifest | A YAML file that describes Kubernetes objects. You apply it with kubectl. |
| Label | A name and value attached to an object, used to find it, such as `app.kubernetes.io/name: app-2048`. |
| Selector | A rule inside an object that picks other objects by their labels. |
| Pod template | The part of a Deployment that describes each pod to create: labels, image, and ports. |
| Owner | The object that created another object and is responsible for it. A ReplicaSet is the owner of its pods. |
| Namespace | A named group of objects inside one cluster. Deleting it deletes everything inside. |
| Rolling update | Replacing old pods with new ones a few at a time, so the app never fully stops. |

---

### 1. Deployment, ReplicaSet, and pods

A Deployment is the object you write to run an app on Kubernetes. It creates a ReplicaSet, and the ReplicaSet creates and replaces the pods.

Imagine you want to run the 2048 web game on your Amazon Elastic Kubernetes Service (Amazon EKS) cluster. One pod is not enough: if it fails, the game goes down. You want five identical pods, always. That goal needs three things:

1. Pods that run the game's container.
2. Something that counts the pods and replaces any that fail.
3. Something you can change later, to roll out a new version safely.

Think of a factory. The pods are the workers on the line. The ReplicaSet is the shift supervisor who keeps exactly five workers on the line. The Deployment is the plant manager who decides how many workers each shift needs, and brings in a new shift when the process changes.

**Important:** Beginners often mix up the Deployment and the ReplicaSet, because both talk about "replicas". The sections below take them one at a time.

#### Pods

A pod's job is to run the game's container. [Lesson 26](26-understanding-kubernetes-pods.md) covers pods. Here, each pod holds one container, a small web server for the game.

#### ReplicaSet: keeps the count right

A ReplicaSet's job is to keep exactly the desired number of pods running. It compares the number it wants with the number that exist, again and again.

![A worker node running three identical pods, each with one container on port 80. A bracket groups the three pods as one ReplicaSet](../images/27-replicaset-pods.png)

The three pods are identical copies, made from the same pod template. Here they share one worker node. A ReplicaSet's pods can also spread across several nodes, and usually should, so one failed EC2 instance cannot take them all down.

#### Let's follow what happens when a pod fails

1. Five game pods are running. The ReplicaSet's desired count is 5.
2. The EC2 instance under one pod fails. That pod is gone.
3. The ReplicaSet controller, in the control plane, counts four matching pods. It wants five.
4. It creates one new pod record from the pod template.
5. The scheduler places the new pod on a healthy worker node, and that node's kubelet starts it.
6. Five pods are running again. Nobody had to act.

#### Deployment: owns the ReplicaSet

The Deployment's job is to hold your desired state and create the ReplicaSet that carries it out. You never write a ReplicaSet yourself.

Why have two objects? Because of updates. When you change the image version in the Deployment, it creates a *new* ReplicaSet for the new version. It then grows the new ReplicaSet and shrinks the old one, a few pods at a time. This is a *rolling update*, and the game stays up throughout. The [Section 3 summary](README.md#stage-7-you-release-a-new-version-of-your-application) follows a rolling update step by step.

| | Deployment | ReplicaSet |
|:---|:---|:---|
| Who creates it | You | The Deployment |
| What it watches | The ReplicaSets it owns | The pods it owns |
| What it fixes | A missing ReplicaSet, or a new version to roll out | A missing or extra pod |
| Use it when | Always: this is what you write for an app | Never directly. Let the Deployment manage it. |

If you delete the ReplicaSet, its pods are deleted with it. The Deployment then sees it has no ReplicaSet for its pod template, and creates a new one. The new ReplicaSet starts five new pods.

This chain is similar to ECS. A Deployment plays the role of an ECS service, which keeps a desired count of tasks running ([Lesson 15](../02-ecs/15-ecs-tasks-and-services.md)).

---

### 2. Labels tie it all together

Labels are how each object finds the objects it manages. A ReplicaSet does not keep a list of pod names. It keeps a label rule and counts every pod that matches.

Think of name tags at a conference. The organiser does not memorise every face. They count everyone wearing a blue "Speaker" tag.

#### The Deployment file

This is the sample 2048 game Deployment from the Amazon EKS Auto Mode documentation. You save it as `C:\eks-demo\02-deployment.yaml`. kubectl reads it and sends it to the cluster's API server.

```yaml
# File: C:\eks-demo\02-deployment.yaml
apiVersion: apps/v1                    # the Kubernetes API group that defines Deployments
kind: Deployment                       # what this file creates
metadata:
  namespace: game-2048                 # create it inside the game-2048 namespace (section 3)
  name: deployment-2048                # the Deployment's name
spec:
  selector:
    matchLabels:
      app.kubernetes.io/name: app-2048 # manage pods that carry this label
  replicas: 5                          # desired state: keep 5 pods running
  template:                            # the pod template: how to build each pod
    metadata:
      labels:
        app.kubernetes.io/name: app-2048   # each new pod gets this label. It MUST match the selector.
    spec:
      containers:
        - image: public.ecr.aws/l6m2t8p7/docker-2048:latest   # the game's image, in Amazon ECR Public
          imagePullPolicy: Always      # pull the image every time a pod starts
          name: app-2048               # the container's name inside the pod
          ports:
            - containerPort: 80        # the game's web server listens on port 80
          resources:
            requests:
              cpu: "0.5"               # reserve half a virtual CPU (vCPU) for each pod
```

#### What must match

**Important:** The selector and the pod template's labels must match. If they do not, the API server rejects the Deployment, because its own pods would not count toward its total.

| Field | What it does |
|:---|:---|
| `spec.selector.matchLabels` | The rule: "my pods carry this label" |
| `spec.template.metadata.labels` | The label stamped on every pod the Deployment creates |
| `containers[].name` | Only the container's name inside the pod. It happens to read `app-2048` here, but it does not need to match anything. |

The Deployment's own name and labels do not have to match anything. The ReplicaSet gets a name made from the Deployment's name plus a hash code, such as `deployment-2048-6d9f8b7c5d`. You can see the chain with:

```powershell
# List the Deployment, its ReplicaSet, and its pods in the game-2048 namespace
#   -n   the namespace to look in
kubectl get deployment,replicaset,pods -n game-2048
```

#### A pod you create by hand with the same label

A ReplicaSet counts *any* pod with a matching label, not only the ones it created. This catches people out.

#### Let's follow what happens when you add a matching pod by hand

1. Five game pods are running. The ReplicaSet wants five.
2. You create a sixth pod by hand, with its own pod file. You give it the label `app.kubernetes.io/name: app-2048`.
3. Your pod has no owner, and its label matches the ReplicaSet's selector. So the ReplicaSet takes ownership of it.
4. The ReplicaSet now counts six pods, but wants five.
5. It deletes one pod to get back to five. Often, that is the pod you just created.

The reverse also holds. If five pods are running, including your hand-made one, and any of them fails, the ReplicaSet replaces it with a pod from its template.

**Important:** Give pods you create by hand labels that no ReplicaSet uses. Otherwise a ReplicaSet may adopt or delete them.

---

### 3. Namespaces

A namespace is a named group of objects inside one cluster. It keeps one app's objects apart from another's, and lets you delete them together.

Think of folders on your laptop. Two folders can each hold a file named `notes.txt`. Deleting a folder deletes everything in it.

#### Creating and using a namespace

You create the namespace first, with its own small file. Every other file for the game then names it in `metadata.namespace`.

```yaml
# File: C:\eks-demo\01-namespace.yaml
apiVersion: v1
kind: Namespace          # this file creates a namespace
metadata:
  name: game-2048        # the namespace's name
```

```powershell
# Create the namespace, then the Deployment inside it
kubectl apply -f C:\eks-demo\01-namespace.yaml
kubectl apply -f C:\eks-demo\02-deployment.yaml

# List the pods in that namespace. Without -n, kubectl looks only in "default".
kubectl get pods -n game-2048
```

**Important:** kubectl looks in the `default` namespace unless you add `-n`. A missing `-n` is the usual reason for "No resources found" when your pods are running fine.

#### The namespaces every cluster starts with

| Namespace | What it holds |
|:---|:---|
| `default` | Objects you create without naming a namespace |
| `kube-system` | Kubernetes' own parts, such as cluster DNS |
| `kube-public` | A few objects anyone can read, even without signing in |
| `kube-node-lease` | Small "I am alive" records from each node |

Some objects belong to the whole cluster, not to a namespace. Nodes are one example. Namespaces themselves are another.

#### Deleting a namespace

A later lesson adds a Service and an Ingress for the game, in the same `game-2048` namespace. Cleaning up then takes one command:

```powershell
# Delete the namespace and everything in it: the Deployment, its ReplicaSet,
# its pods, and the Service and Ingress. It shows "Terminating" for a short time.
kubectl delete namespace game-2048
```

**Warning:** Deleting a namespace cannot be undone, and kubectl does not ask "are you sure?". Never delete `default` or `kube-system`, and check the name twice in a shared cluster.

---

### 4. Putting it together

This view shows the whole chain at once. The Deployment owns the ReplicaSet, the ReplicaSet owns the pods, and all of them live in one namespace.

```mermaid
flowchart TD
    you["You<br/>kubectl apply"]
    subgraph ns["Namespace: game-2048"]
        dep["Deployment: deployment-2048<br/>replicas: 5<br/>selector: app-2048"]
        rs["ReplicaSet: deployment-2048-6d9f8b7c5d<br/>keeps 5 pods running"]
        subgraph pods["Pods, each labelled app-2048"]
            p1["Pod 1"]
            p2["Pod 2"]
            p3["Pod 3"]
            p4["Pod 4"]
            p5["Pod 5"]
        end
        dep -- "creates and owns" --> rs
        rs -- "creates, counts,<br/>and replaces" --> pods
    end
    you --> dep
    style ns fill:#2d4a2d,stroke:#7fbf7f,color:#ffffff
    style dep fill:#5a3a1e,stroke:#d5a05b,color:#ffffff
    style rs fill:#1e3a5f,stroke:#5b9bd5,color:#ffffff
    style pods fill:#3a3a3a,stroke:#bbbbbb,color:#ffffff
```

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "I should write a ReplicaSet for my app." | Write a Deployment. It creates and updates the ReplicaSet for you. |
| "Deleting a pod stops my app." | The ReplicaSet starts a replacement. Delete the Deployment instead. |
| "A pod I create by hand is never touched by a ReplicaSet." | If its labels match a ReplicaSet's selector, the ReplicaSet adopts it, and may delete it. |
| "The ReplicaSet's name must match the container names." | The ReplicaSet is named after the Deployment plus a hash. What must match is the selector and the pod template's labels. |
| "kubectl shows every pod in the cluster." | It shows only the `default` namespace unless you add `-n` or `--all-namespaces`. |
| "Deleting a namespace removes the worker nodes too." | Nodes are not in any namespace. They stay, and Auto Mode removes empty ones later. |

---

### Test yourself

<details>
<summary>1. Put these in order of who creates whom: pod, Deployment, ReplicaSet.</summary>

You create the Deployment. The Deployment creates the ReplicaSet. The ReplicaSet creates the pods.

</details>

<details>
<summary>2. A Deployment has replicas: 5. You delete its ReplicaSet. What happens?</summary>

The ReplicaSet's five pods are deleted with it. The Deployment sees it has no ReplicaSet, creates a new one, and the new ReplicaSet starts five new pods.

</details>

<details>
<summary>3. Which two fields in a Deployment must carry matching labels, and why?</summary>

`spec.selector.matchLabels` and `spec.template.metadata.labels`. The selector is how the ReplicaSet finds its pods. If the pods it creates did not match, it would never count them.

</details>

<details>
<summary>4. Why put all of an app's objects in one namespace?</summary>

So they stay apart from other apps, and so `kubectl delete namespace` removes all of them in one step.

</details>

You should be able to explain these without looking:

- What a Deployment does that a ReplicaSet does not.
- How a ReplicaSet decides which pods are "its" pods.
- What `kubectl delete namespace` removes, and what it leaves.

---

### Practical notes

#### Defaults worth knowing

- A rolling update keeps at least 75% of the desired pods running, and runs at most 125%, by default.
- `kubectl rollout status deployment/deployment-2048 -n game-2048` shows whether a rollout has finished.
- `kubectl rollout undo deployment/deployment-2048 -n game-2048` goes back to the previous version.

#### Safety

- Use one namespace per app or per team. Then a `delete namespace` cannot touch anyone else's objects.
- The `latest` image tag changes over time. Pin a version tag in real projects, so every pod runs the same code.

#### Pitfalls

- Editing a pod by hand is wasted work. The next replacement pod comes from the Deployment's template. Change the Deployment instead.
- The `docker-2048` image runs only on x86_64 (Intel or AMD) nodes. It fails on Arm-based EC2 instances such as Graviton.

---

## My notes / practice

- [ ] Without looking, draw the chain from Deployment to ReplicaSet to pods. Label which field connects each pair.
- [ ] Explain, out loud, why a hand-made pod with a matching label might vanish.
- [ ] On an Auto Mode cluster (see [Lesson 21](21-what-is-eks.md#my-notes--practice)), deploy the game and watch the ReplicaSet at work.

  **Warning:** The cluster costs $0.10 per hour, and Auto Mode launches billable EC2 instances for the five pods. Delete everything the same day.

  ```powershell
  # Create the namespace and the Deployment from the two files above
  kubectl apply -f C:\eks-demo\01-namespace.yaml
  kubectl apply -f C:\eks-demo\02-deployment.yaml

  # See the Deployment, its ReplicaSet, and its five pods
  kubectl get deployment,replicaset,pods -n game-2048

  # Show each pod's labels
  #   --show-labels   add a LABELS column
  kubectl get pods -n game-2048 --show-labels

  # Delete one pod (copy a real name from the list), then watch a replacement start
  #   -w   keep watching for changes. Press Ctrl+C to stop.
  kubectl delete pod deployment-2048-6d9f8b7c5d-abcde -n game-2048
  kubectl get pods -n game-2048 -w
  ```

  Cleanup:

  ```powershell
  # Delete the namespace and everything in it
  kubectl delete namespace game-2048

  # Confirm it is gone. It may show "Terminating" for a short time first.
  kubectl get namespaces

  # Then delete the cluster as in Lesson 21's practice task
  eksctl delete cluster -f C:\eks-demo\demo-auto.yaml
  ```

---

| Previous | Course | Next |
|:---|:---:|---:|
| [← Understanding Kubernetes Pods](26-understanding-kubernetes-pods.md) | [Course index](../README.md) | Lesson 28 (notes not written yet) |
