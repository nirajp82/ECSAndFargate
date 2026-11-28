# Lesson 12 — Demo: Modify an ECS Cluster

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 2:** ECS &nbsp;·&nbsp; **Completed:** November 27, 2026

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 11: Launch a Web Server as a Task](11-launch-web-server-as-a-task.md) | [Course index](../README.md) | Lesson 13 (notes not written yet) |

---

**On this page**

| Section | What it covers |
|:---|:---|
| [Revision summary](#revision-summary) | The whole lesson on one screen |
| [Words to know](#words-to-know) | Every term, in plain words |
| [1. Stop the running tasks](#1-stop-the-running-tasks) | Why the tasks go first, and how to stop them |
| [2. Shrink the Auto Scaling group to zero](#2-shrink-the-auto-scaling-group-to-zero) | Desired, minimum, and maximum capacity |
| [3. Choose smaller hosts with a new launch template version](#3-choose-smaller-hosts-with-a-new-launch-template-version) | Launch template versions, and pointing the group at one |
| [4. Run tasks on an empty cluster](#4-run-tasks-on-an-empty-cluster) | How ECS starts hosts by itself |
| [Common mix-ups](#common-mix-ups) | Wrong ideas beginners often have |
| [Test yourself](#test-yourself) | Four quiz questions |
| [Practical notes](#practical-notes) | Cost, timing, and safe changes |
| [My notes / practice](#my-notes--practice) | Hands-on tasks and cleanup |

---

### Revision summary

**Why it matters:** Idle container hosts cost money all day. You can shrink a cluster to zero hosts and let ECS start hosts again only when tasks need them.

#### What you do

1. In Amazon Elastic Container Service (ECS), you stop the two `WebServers` tasks on the `ECSDemo` cluster.
2. In Amazon EC2 Auto Scaling, you set the cluster's Auto Scaling group to desired 0 and minimum 0. The group terminates both container hosts.
3. In Amazon EC2, you create version 2 of the cluster's launch template with instance type `t3.medium` instead of `t3.large`. You set the Auto Scaling group to use version 2.
4. You run two tasks on the empty cluster. ECS asks the group for hosts, two `t3.medium` hosts start, and the tasks run on them after a few minutes.
5. You stop all tasks again to clean up.

#### The three capacity numbers of an Auto Scaling group

| Number | What it means | Value in this lesson |
|:---|:---|:---|
| Desired capacity | How many hosts the group runs right now | 2, then 0 |
| Minimum capacity | The group never goes below this | 2, then 0 |
| Maximum capacity | The group never goes above this | 5, unchanged |

Desired must sit between minimum and maximum. ECS managed scaling changes only the desired number. It never changes the minimum or maximum, so you must lower the minimum yourself.

#### Launch template versions

A launch template keeps every saved version, numbered 1, 2, 3. The Auto Scaling group uses a chosen version: a fixed number, **Latest**, or **Default**. A new version affects only hosts started after the change. Hosts that are already running keep their old settings until they are replaced.

#### Running tasks with no hosts

- With the cluster's **capacity provider strategy**, ECS keeps the tasks in `PROVISIONING` and scales the group out. From zero hosts, ECS always starts two hosts first.
- With **launch type EC2**, capacity providers ignore the task. Nothing starts hosts, and the task cannot be placed.
- Expect a wait of a few minutes while the hosts boot and register.

#### When to use each choice

| Choice | Use it when | Example |
|:---|:---|:---|
| Minimum 0 hosts | Cost matters more than start-up speed | A test cluster used a few hours a week |
| Minimum 2 or more hosts | Tasks must start within seconds | A production web shop |
| Fixed launch template version | You want to choose exactly when hosts change | Production, where every change is reviewed |
| **Latest** version | You want every new version used at once | A practice cluster |
| Capacity provider strategy | The cluster has managed scaling and may need new hosts | Running tasks on a cluster scaled to zero |
| Launch type EC2 | Enough hosts are already running | A quick test on a busy cluster |

**Warning:** Two `t3.medium` hosts cost about $2 per day in `us-west-2`. Stop the tasks and set desired capacity to 0 when you finish.

#### Key takeaways

- **A manager asks why the test cluster costs money at night:** Its Auto Scaling group keeps hosts running at the minimum. Set the minimum to 0 so managed scaling can remove idle hosts.
- **A teammate changes the instance type in the launch template, but the hosts are still large:** The running hosts keep their old settings. Point the group at the new version, then replace the hosts, for example with an instance refresh.
- **A developer runs a task on an empty cluster and it waits in `PROVISIONING`:** This is normal. ECS is starting hosts, which takes a few minutes.

---

### Words to know

| Term | Plain meaning |
|:---|:---|
| Auto Scaling group | A group of EC2 instances in Amazon EC2 Auto Scaling that keeps a chosen number of instances running. [Lesson 10](10-create-an-ecs-cluster.md#2-set-up-the-container-hosts) created one for the cluster. |
| Desired capacity | The number of instances the group should run now. The group starts or terminates instances to match it. |
| Minimum and maximum capacity | The lowest and highest number of instances the group may run. |
| Container host | An EC2 instance that runs Docker and the ECS agent and is registered with a cluster. ECS also calls it a *container instance*. |
| Capacity provider | The link between an ECS cluster and its source of compute, here the Auto Scaling group. |
| Managed scaling | A capacity provider setting. When it is on, ECS changes the group's desired capacity to fit the tasks. |
| Capacity provider strategy | The rule a task uses to pick a capacity provider. Each cluster has a default strategy. |
| Launch type | The older way to say where a task runs: `EC2` or `FARGATE`. A task uses either a launch type or a capacity provider strategy, not both. |
| Launch template | A saved recipe in Amazon EC2 for new instances: the disk image (AMI), instance type, IAM role, and more. |
| Launch template version | One saved copy of a launch template. Each edit creates a new numbered version; old versions stay. |
| Instance type | The size of an EC2 instance. `t3.large` has 2 vCPU and 8 GiB of memory; `t3.medium` has 2 vCPU and 4 GiB. |
| Instance refresh | An Amazon EC2 Auto Scaling feature that replaces running instances, a few at a time, so they use the current launch template. |
| `PROVISIONING` | The first status of a task. In this lesson it means the task is waiting for a host to exist. |

---

### 1. Stop the running tasks

Imagine the `ECSDemo` cluster from [Lesson 10](10-create-an-ecs-cluster.md) has two `t3.large` hosts running all day. You only use it for practice in the evening. You want three things:

- No hosts running when you are not practising, so you pay nothing for them.
- Smaller, cheaper hosts when you do practise.
- ECS starting those hosts by itself when you run a task.

The first job is to stop the two `WebServers` tasks from [Lesson 11](11-launch-web-server-as-a-task.md). A host that runs tasks is in use, so you clear the hosts before you remove them. It is like asking diners to leave before you close a restaurant table.

#### Steps in the console

1. In the ECS console, you choose **Clusters**, then `ECSDemo`, then the **Tasks** tab.
2. You select both tasks and choose **Stop**, then **Stop selected**.
3. The ECS agent on each host sends each container a stop signal. The tasks move to `STOPPED`.

These were standalone tasks, so nothing starts them again.

#### The same with the AWS CLI

```powershell
# List the task IDs in the cluster
aws ecs list-tasks --region us-west-2 --cluster ECSDemo

# Stop one task; repeat for each task ID from list-tasks
#   --reason : free text that appears in the task's details
aws ecs stop-task --region us-west-2 --cluster ECSDemo `
  --task 0a1b2c3d4e5f60789abcdef012345678 --reason "Shrinking the cluster"
```

---

### 2. Shrink the Auto Scaling group to zero

The Auto Scaling group's job is to keep a chosen number of hosts running. To run no hosts, you change that number to zero.

**Important:** ECS and the Auto Scaling group both use the word "desired". The desired count of a task or service is a number of tasks. The desired capacity of the Auto Scaling group is a number of hosts. Changing one does not directly change the other.

#### Where to find the group

In ECS, `ECSDemo`, the **Infrastructure** tab lists the capacity provider. Its Auto Scaling group link opens the group in the EC2 console. You can also go to EC2, **Auto Scaling groups**. The group's name starts with `Infra-ECS-Cluster-ECSDemo`, because AWS CloudFormation created it.

#### What you change

1. On the group's **Details** tab, under **Group details**, you choose **Edit**.
2. You set **Desired capacity** to `0` and **Min desired capacity** to `0`. You leave **Max desired capacity** at `5`.
3. You choose **Update**.
4. Amazon EC2 Auto Scaling terminates both hosts. After a minute or two, EC2, **Instances** shows them as **Terminated**.

**Important:** You must lower the minimum as well. Desired capacity can never be below the minimum, so the console rejects desired 0 with minimum 2.

#### Why you set desired by hand

Managed scaling would remove idle hosts by itself, once the minimum is 0. It is slow on purpose, though. It waits 15 minutes of low use before it scales in, and it removes hosts in steps. Setting desired to 0 yourself removes them at once.

**Warning:** AWS advises against managing the desired capacity of this group with any other scaling policy. A one-off manual change is fine. Do not edit the target tracking policy named after ECS; change managed scaling settings on the capacity provider instead.

#### What you cannot change here

Some settings stay fixed. You cannot rename the Auto Scaling group. You also cannot point an existing capacity provider at a different group; you would create a new capacity provider instead.

#### The same with the AWS CLI

```powershell
# Find the group name: groups whose name contains ECSDemo
aws autoscaling describe-auto-scaling-groups --region us-west-2 `
  --query "AutoScalingGroups[?contains(AutoScalingGroupName,'ECSDemo')].[AutoScalingGroupName,MinSize,DesiredCapacity,MaxSize]" `
  --output table

# Set minimum and desired to 0; the maximum stays at 5
$asg = "Infra-ECS-Cluster-ECSDemo-a1b2c3d4-ECSAutoScalingGroup-EXAMPLE"   # your group name
aws autoscaling update-auto-scaling-group --region us-west-2 `
  --auto-scaling-group-name $asg `
  --min-size 0 `
  --desired-capacity 0
```

---

### 3. Choose smaller hosts with a new launch template version

The launch template's job is to describe each new host: its disk image, size, and role. To get smaller hosts, you save a new version of the template with a smaller instance type. Then you tell the Auto Scaling group to use that version.

#### Step 1: create version 2 of the launch template

1. In EC2, you choose **Launch templates** and select the cluster's template. Its name also starts with `Infra-ECS-Cluster-ECSDemo` (open the Auto Scaling group's **Launch template** section to see it).
2. You choose **Actions**, then **Modify template (Create new version)**.
3. In **Template version description**, you type `version 2`.
4. You keep the same Amazon Machine Image (AMI). It is the ECS-optimized AMI, so Docker and the ECS agent are already installed.
5. You change **Instance type** from `t3.large` to `t3.medium`. The `t3.medium` has the same 2 vCPU, half the memory (4 GiB), and half the price.
6. You leave the network settings empty. The Auto Scaling group already chooses the subnets.
7. You choose **Create template version**.

Version 1 still exists. You can go back to it at any time.

#### Step 2: point the Auto Scaling group at version 2

1. In EC2, **Auto Scaling groups**, you select the group. On the **Details** tab, under **Launch template**, you choose **Edit**.
2. Under **Version**, you choose `2`. You leave the subnets as they are: the two private subnets.
3. You choose **Update**.

The **Version** list offers three kinds of choice.

| Version choice | What the group uses | Use it when |
|:---|:---|:---|
| A number, such as `2` | That version, until you change it | You want to decide when hosts change |
| Latest | The newest version, as soon as it is saved | Every change should apply at once |
| Default | The version marked as default on the template | One team owns the template and marks tested versions |

**Important:** Changing the version does not touch running hosts. Only hosts started afterwards use `t3.medium`. In this lesson no hosts are running, so every new host will be a `t3.medium`. On a busy cluster you would replace old hosts with an **instance refresh**.

The **Network** section of the same group lets you add a third subnet, for example in a third Availability Zone. You keep two here.

#### The same with the AWS CLI

```powershell
# Find the launch template the group uses
aws autoscaling describe-auto-scaling-groups --region us-west-2 --auto-scaling-group-names $asg `
  --query "AutoScalingGroups[0].LaunchTemplate"

# Create version 2: copy everything from version 1, change only the instance type
$lt = "Infra-ECS-Cluster-ECSDemo-a1b2c3d4-ECSLaunchTemplate-EXAMPLE"     # your template name
aws ec2 create-launch-template-version --region us-west-2 `
  --launch-template-name $lt `
  --source-version 1 `
  --version-description "version 2" `
  --launch-template-data '{\"InstanceType\":\"t3.medium\"}'              # only the fields that change

# Point the group at version 2
aws autoscaling update-auto-scaling-group --region us-west-2 `
  --auto-scaling-group-name $asg `
  --launch-template "LaunchTemplateName=$lt,Version=2"
```

---

### 4. Run tasks on an empty cluster

The cluster now has zero hosts. You run two tasks anyway and watch ECS start hosts for them. This works because the capacity provider has **managed scaling** turned on.

#### Steps in the console

1. In ECS, `ECSDemo`, the **Tasks** tab, you choose **Run new task**.
2. Under **Compute options**, you keep **Capacity provider strategy** and the cluster default (the Auto Scaling group capacity provider).
3. You pick family `WebServers`, its latest revision, and **Desired tasks** `2`.
4. You choose **Create**.

**Important:** Do not choose **Launch type** EC2 here. Capacity providers ignore tasks that use a launch type. With no hosts, the task fails to place, and no host starts.

#### Let's follow what happens

1. **You** ask ECS for two `WebServers` tasks through the capacity provider strategy.
2. **ECS** finds no host to place them on. It keeps both tasks in `PROVISIONING`. Desired status is `RUNNING`, so ECS keeps working towards it.
3. **ECS managed scaling** sees tasks waiting with no hosts. It publishes a metric to Amazon CloudWatch named `CapacityProviderReservation`. The metric is above the target, which means more hosts are needed.
4. **The target tracking policy** on the Auto Scaling group reads that metric and raises desired capacity from 0 to 2. From zero hosts, ECS always starts with two.
5. **Amazon EC2 Auto Scaling** launches two instances from launch template version 2. They are `t3.medium`, in the private subnets.
6. **The ECS agent** on each new host starts and registers the host with `ECSDemo`. This takes a few minutes in total.
7. **ECS** places one task on each host. Each agent pulls `nginx:latest` and starts the container, and the tasks reach `RUNNING`.

```mermaid
sequenceDiagram
    participant You
    participant ECS as ECS (cluster ECSDemo)
    participant CW as CloudWatch metric
    participant ASG as Auto Scaling group
    participant Host as New t3.medium hosts
    You->>ECS: Run 2 tasks (capacity provider strategy)
    ECS->>ECS: No hosts, tasks wait in PROVISIONING
    ECS->>CW: CapacityProviderReservation above target
    CW->>ASG: Target tracking sets desired 0 to 2
    ASG->>Host: Launch 2 instances from version 2
    Host->>ECS: ECS agent registers each host
    ECS->>Host: Place one task on each host
    Host->>ECS: Containers running
```

#### EC2 hosts versus Fargate here

| | EC2 capacity provider | Fargate |
|:---|:---|:---|
| Hosts at zero | Possible with minimum 0, but the first task waits minutes for hosts | There are no hosts to manage |
| Start-up time | Host boot plus task start | Task start only, usually under a minute |
| Use it when | You need host control or cheap steady capacity | Work is occasional and you want no idle cost |

#### The same with the AWS CLI

```powershell
# Run two tasks through the capacity provider, not a launch type
#   --capacity-provider-strategy : which capacity provider to use; weight is its share
#   (find the provider name on the cluster's Infrastructure tab)
aws ecs run-task --region us-west-2 --cluster ECSDemo `
  --task-definition WebServers --count 2 `
  --capacity-provider-strategy capacityProvider=Infra-ECS-Cluster-ECSDemo-a1b2c3d4-AsgCapacityProvider-EXAMPLE,weight=1

# Watch the new hosts start, and check their instance type
aws ec2 describe-instances --region us-west-2 `
  --filters "Name=tag:aws:autoscaling:groupName,Values=$asg" `
  --query "Reservations[].Instances[].[InstanceId,InstanceType,State.Name]" --output table
```

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "Editing the launch template changes my running hosts." | Running hosts keep their old settings. Only new hosts use the new version, unless you replace the old ones. |
| "Setting desired to 0 is enough." | Desired cannot be below the minimum. Lower the minimum to 0 too. |
| "A cluster with zero hosts cannot run tasks." | With managed scaling and a capacity provider strategy, ECS starts hosts for the tasks. It only takes longer. |
| "Launch type EC2 also triggers managed scaling." | Capacity providers ignore tasks that use a launch type. Use the capacity provider strategy. |
| "Two tasks started two hosts because each task needs one host." | From zero hosts, ECS always starts two hosts first, whatever the task count. |

---

### Test yourself

<details>
<summary>1. You set desired capacity to 0 but leave the minimum at 2. What happens?</summary>

The change is rejected. Desired capacity must be between the minimum and the maximum, so you must lower the minimum to 0 first or at the same time.
</details>

<details>
<summary>2. You save launch template version 2 with <code>t3.medium</code>, but your two running hosts are still <code>t3.large</code>. Why?</summary>

A new version only affects hosts started later, and only if the group uses that version. Point the group at version 2, then replace the running hosts, for example with an instance refresh.
</details>

<details>
<summary>3. The cluster has no hosts. You run a task with launch type EC2. Does a host start?</summary>

No. Capacity providers ignore tasks that use a launch type, so managed scaling never sees the task. Run it with the capacity provider strategy instead.
</details>

<details>
<summary>4. Why do the tasks take minutes to start on an empty cluster?</summary>

ECS must first scale the Auto Scaling group out. The new EC2 instances boot, the ECS agent registers each one, and only then can ECS place the tasks and pull the image.
</details>

You should be able to explain these without looking:

1. The difference between desired capacity of the Auto Scaling group and desired tasks in ECS.
2. Every step from **Run new task** on an empty cluster to a running container.
3. Why a new launch template version does not change running hosts.

---

### Practical notes

#### Cost

- A `t3.large` costs about $0.083 per hour in `us-west-2`; a `t3.medium` costs about $0.042. Pick the smallest type your tasks fit on.
- With minimum 0, an idle cluster costs nothing for hosts. The NAT gateway from [Lesson 9](09-configure-vpc-and-networking.md) still bills by the hour.
- Each host also has a root EBS disk, billed while the host exists.

#### Timing

- Scaling out from zero takes a few minutes before tasks run. Keep a minimum of 1 or 2 hosts where users are waiting.
- Managed scaling waits 15 minutes after a scale-out, and needs 15 minutes of low use, before it removes hosts.

#### Safe changes

- Keep the ECS-optimized AMI when you change the instance type. Another AMI may lack Docker and the ECS agent, so its hosts never join the cluster.
- A smaller instance type must still fit your largest task. A task that needs more memory than one host has can never be placed.
- Do not remove the `AmazonECSManaged` tag from the Auto Scaling group. ECS uses it to manage the group.

---

## My notes / practice

These tasks need the `ECSDemo` cluster from [Lesson 10](10-create-an-ecs-cluster.md) and the `WebServers` task definition from [Lesson 11](11-launch-web-server-as-a-task.md), in `us-west-2`.

- [ ] **Stop all tasks** on `ECSDemo`, as in section 1.
- [ ] **Shrink to zero.** Set minimum and desired capacity to 0. In EC2, **Instances**, watch both hosts change to **Terminated**.
- [ ] **Create launch template version 2** with `t3.medium`, and point the group at it. In **Launch templates**, open the **Versions** list and compare versions 1 and 2.
- [ ] **See the launch type difference.** On the empty cluster, run one task with **Launch type** EC2. Read why it cannot be placed, and confirm no host starts.
- [ ] **Run two tasks on the empty cluster** with the capacity provider strategy. Time how long they take to reach `RUNNING`, and check that the new hosts are `t3.medium`.

  **Warning:** The two new hosts start billing as soon as they launch, about $2 per day together.
- [ ] **Clean up:**
  1. In ECS, `ECSDemo`, **Tasks** tab, select all tasks and choose **Stop**, then **Stop all**.
  2. In EC2, **Auto Scaling groups**, set desired capacity to 0 (minimum is already 0). Wait until both hosts are **Terminated**.
  3. If you are not continuing today, delete the cluster and the network stack as in [Lesson 10](10-create-an-ecs-cluster.md#my-notes--practice).

  ```powershell
  # The same cleanup with the CLI
  aws ecs stop-task --region us-west-2 --cluster ECSDemo --task 0a1b2c3d4e5f60789abcdef012345678  # repeat for each task ID
  $asg = "Infra-ECS-Cluster-ECSDemo-a1b2c3d4-ECSAutoScalingGroup-EXAMPLE"                       # your group name
  aws autoscaling update-auto-scaling-group --region us-west-2 --auto-scaling-group-name $asg `
    --min-size 0 --desired-capacity 0                                                             # terminate all hosts
  ```

---

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 11: Launch a Web Server as a Task](11-launch-web-server-as-a-task.md) | [Course index](../README.md) | Lesson 13 (notes not written yet) |
