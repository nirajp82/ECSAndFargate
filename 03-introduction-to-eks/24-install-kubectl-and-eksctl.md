# Lesson 24 — Install kubectl and eksctl

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 3:** Introduction to EKS &nbsp;·&nbsp; **Completed:** December 20, 2026

| Previous | Course | Next |
|:---|:---:|---:|
| Lesson 23 (notes not written yet) | [Course index](../README.md) | [Pods, Services, and Nodes →](25-pods-services-and-nodes.md) |

---

**On this page**

| Section | What it covers |
|:---|:---|
| [Revision summary](#revision-summary) | The whole lesson on one screen |
| [Words to know](#words-to-know) | Every term, in plain words |
| [1. Two tools, two jobs](#1-two-tools-two-jobs) | What kubectl does, what eksctl does, and who each one talks to |
| [2. Install kubectl](#2-install-kubectl) | Pick a version, download it, and check the file |
| [3. Put C:\bin on your PATH](#3-put-cbin-on-your-path) | Why PATH matters, and how Windows finds a command |
| [4. Install eksctl](#4-install-eksctl) | Download, unzip, and check eksctl |
| [5. Putting it together](#5-putting-it-together) | The files each tool reads, and what is still missing |
| [Common mix-ups](#common-mix-ups) | Wrong ideas beginners often have |
| [Test yourself](#test-yourself) | Four quiz questions |
| [Practical notes](#practical-notes) | Versions, security, and pitfalls |
| [My notes / practice](#my-notes--practice) | Hands-on tasks and cleanup |

---

### Revision summary

#### The two tools

| | kubectl | eksctl |
|:---|:---|:---|
| What it is | The official Kubernetes command-line tool | A command-line tool made only for Amazon EKS clusters |
| Who it talks to | The cluster's Kubernetes API server | AWS services, such as AWS CloudFormation and Amazon EKS |
| Typical command | `kubectl get pods` | `eksctl create cluster` |
| Use it when | You deploy and manage apps inside a cluster | You create, change, or delete the cluster itself |

#### Install steps on Windows

1. In PowerShell, download `kubectl.exe` from the Amazon EKS download link with `curl.exe -O`.
2. Optionally, download the `.sha256` file and compare it with `Get-FileHash kubectl.exe`.
3. Create the folder `C:\bin` and move `kubectl.exe` into it.
4. Add `C:\bin` to your user `Path` environment variable.
5. Download `eksctl_windows_amd64.zip` from the eksctl GitHub releases page, and unzip it into `C:\bin`.
6. Close PowerShell and open a new window, so it reads the new `Path`.
7. Check both tools with `kubectl version --client` and `eksctl version`.

#### Rules to remember

- Your kubectl version must be within one minor version of the cluster's version. A 1.36 kubectl works with 1.35, 1.36, and 1.37 clusters.
- The kubectl from Amazon EKS is identical to the upstream Kubernetes kubectl.
- After install, kubectl knows no cluster. `aws eks update-kubeconfig` or `eksctl create cluster` writes the connection details later.
- eksctl uses your AWS credentials, the same ones the AWS CLI uses.
- Installing both tools is free. Only the clusters they create cost money.

#### When to use user or system PATH

| Choice | Use it when | Example |
|:---|:---|:---|
| User `Path` | Only you need the tools, or you are not an administrator | Your own work laptop |
| System `Path` | Every user on the computer needs the tools | A shared build computer |

#### Key takeaways

- **A teammate types `kubectl` and gets "not recognized".** Either `C:\bin` is not on `Path`, or PowerShell was opened before the change. Open a new PowerShell window and try again.
- **A new team member asks which tool creates the cluster.** eksctl creates and deletes the cluster. kubectl then deploys the apps that run inside it.
- **A cluster runs Kubernetes 1.34 and your kubectl is 1.36.** That is two minor versions apart, which is outside the supported range. Install a 1.33, 1.34, or 1.35 kubectl.

---

### Words to know

| Term | Plain meaning |
|:---|:---|
| Command-line tool | A program you run by typing its name in a terminal, such as PowerShell. |
| Binary | A ready-to-run program file, such as `kubectl.exe`. You do not build it yourself. |
| kubectl | The official Kubernetes command-line tool. It sends your requests to a cluster's API server. |
| eksctl | A command-line tool that creates and manages Amazon EKS clusters with one command. |
| API server | The front door of a Kubernetes cluster's control plane ([Lesson 21](21-what-is-eks.md)). |
| AWS CloudFormation | An AWS service that builds a set of AWS resources from a template file, as one unit called a *stack*. |
| Minor version | The middle number in a version such as 1.36.2. Here, the minor version is 36. |
| Checksum | A long code calculated from a file. If one byte of the file changes, the code changes. |
| Environment variable | A named setting that Windows gives to every program it starts. |
| `Path` | The environment variable that lists the folders Windows searches for a command. |
| kubeconfig file | The file that tells kubectl which cluster to talk to and how to sign in. Default: `C:\Users\<you>\.kube\config`. |
| AWS credentials | Your AWS access keys. The AWS CLI and eksctl read them from `C:\Users\<you>\.aws\credentials`. |

---

### 1. Two tools, two jobs

kubectl manages what runs *inside* a Kubernetes cluster. eksctl manages the Amazon EKS cluster *itself*.

Imagine you want to run three copies of `MyWebApi`, a .NET web API, on Amazon Elastic Kubernetes Service (Amazon EKS). You need two things done. First, someone must build the cluster. Second, someone must tell the cluster to run your app. Each tool does one of these jobs.

Think of a new office. eksctl is the builder who puts up the building. kubectl is the office manager who tells the staff inside what to do.

**Important:** The two tools are easy to mix up because both have "ctl" (control) in their names. They talk to different things.

#### kubectl: manages apps inside the cluster

kubectl's job is to send your requests to a cluster's Kubernetes API server. You use it every day to deploy and check apps.

- `kubectl get pods` asks the API server which pods are running.
- `kubectl apply -f my-web-api.yaml` asks the API server to run what the file describes.

kubectl is not an AWS tool. It works with any Kubernetes cluster, on AWS, on another cloud, or on your laptop.

#### eksctl: builds and removes the cluster

eksctl's job is to create, change, and delete Amazon EKS clusters. One command does work that would take many AWS CLI commands.

For example, `eksctl create cluster` builds a Virtual Private Cloud (VPC), AWS Identity and Access Management (IAM) roles, the EKS cluster, and its worker nodes. Behind the scenes, eksctl writes an AWS CloudFormation template and asks AWS CloudFormation to build it.

eksctl only works with Amazon EKS. It is maintained in the `eksctl-io` project on GitHub, and AWS publishes its install guide.

#### Who talks to whom

```mermaid
flowchart LR
    subgraph laptop["Your laptop: C:\bin"]
        k["kubectl.exe"]
        e["eksctl.exe"]
    end
    subgraph aws["Your AWS account, one Region"]
        cf["AWS CloudFormation"]
        eks["Amazon EKS"]
        subgraph cluster["EKS cluster"]
            api["Kubernetes API server"]
            pods["Your pods"]
        end
    end
    e -- "create, change, delete<br/>the cluster" --> cf
    cf --> eks
    eks --> cluster
    k -- "deploy and check apps" --> api
    api --> pods
    style laptop fill:#1e3a5f,stroke:#5b9bd5,color:#ffffff
    style aws fill:#2d4a2d,stroke:#7fbf7f,color:#ffffff
    style cluster fill:#3a3a3a,stroke:#bbbbbb,color:#ffffff
```

---

### 2. Install kubectl

Installing kubectl means downloading one file, `kubectl.exe`, and putting it where Windows can find it. There is no installer to run.

All commands here run in Windows PowerShell. The folder layout you will end up with is:

```text
C:\bin\
├── kubectl.exe     you download it; PowerShell runs it when you type kubectl
└── eksctl.exe      you unzip it here in section 4
```

#### Step 1: Pick the kubectl version

Pick the version that matches the cluster you will manage.

**Important:** kubectl must be within one minor version of the cluster's control plane. A 1.36 kubectl works with clusters on 1.35, 1.36, and 1.37. It is not supported with a 1.34 cluster.

Amazon EKS offers Windows downloads for Kubernetes 1.32 to 1.36. If you have no cluster yet, pick the newest version. New clusters usually start on the newest version.

#### Step 2: Download kubectl.exe

You run this command in PowerShell. `curl.exe` downloads the file from Amazon Simple Storage Service (Amazon S3), AWS file storage, into the current folder.

```powershell
# Download kubectl 1.36.2 for 64-bit Windows into the current folder
#   curl.exe   the real curl program. In Windows PowerShell, plain "curl" runs a different command.
#   -O         save the file under its own name, kubectl.exe
curl.exe -O https://s3.us-west-2.amazonaws.com/amazon-eks/1.36.2/2026-07-05/bin/windows/amd64/kubectl.exe
```

For another version, only the version and date parts of the link change. For example, 1.32 is `amazon-eks/1.32.13/2026-07-05/...`. Copy the exact link from the [AWS kubectl install page](https://docs.aws.amazon.com/eks/latest/userguide/install-kubectl.html), because AWS updates the links.

#### Step 3: Check the file (optional)

A checksum proves the file arrived complete and unchanged. AWS publishes the expected checksum next to each file.

```powershell
# Download the expected checksum for the same version
curl.exe -O https://s3.us-west-2.amazonaws.com/amazon-eks/1.36.2/2026-07-05/bin/windows/amd64/kubectl.exe.sha256

# Calculate the checksum of the file you downloaded (SHA256 is the default)
Get-FileHash kubectl.exe

# Show the expected checksum that AWS published
Get-Content kubectl.exe.sha256
```

The two codes must match. `Get-FileHash` prints capital letters, and the `.sha256` file may use small letters. That difference does not matter.

#### Step 4: Move kubectl.exe into C:\bin

You create the folder once, then move the file into it.

```powershell
# Create the folder. -Force means "no error if it already exists".
New-Item -ItemType Directory -Force C:\bin

# Move kubectl.exe from the current folder into C:\bin
Move-Item .\kubectl.exe C:\bin\
```

You can do the same in File Explorer: create `C:\bin`, then cut and paste `kubectl.exe` into it.

---

### 3. Put C:\bin on your PATH

`Path` is a list of folders. When you type a command, Windows searches these folders for a matching program.

Think of a phone's contact list. You can call a friend by name only if their name is in the list. Without it, you must dial the full number every time. Without `Path`, you would type `C:\bin\kubectl.exe` every time.

#### Let's follow what happens when you type kubectl

1. You type `kubectl version --client` in PowerShell and press Enter.
2. PowerShell checks whether `kubectl` is one of its own commands or aliases. It is not.
3. PowerShell reads the `Path` environment variable it received when the window opened.
4. It searches each folder in `Path`, in order, for `kubectl.exe`.
5. It finds `C:\bin\kubectl.exe` and runs it.
6. If no folder holds `kubectl.exe`, PowerShell prints "The term 'kubectl' is not recognized".

**Important:** Step 3 explains why you must open a new PowerShell window. A window reads `Path` only once, when it starts. A window that was already open keeps the old list.

#### User Path or system Path

Windows keeps two `Path` lists and joins them together. The user list applies only to you. The system list applies to everyone on the computer.

| Choice | Who sees it | Use it when |
|:---|:---|:---|
| User `Path` | Only your Windows account. No administrator rights needed. | You are the only person using these tools |
| System `Path` | Every account on the computer. Needs administrator rights. | Several people or build jobs share the computer |

#### Add C:\bin in Windows settings

1. Press the Windows key, type **environment variables**, and choose **Edit environment variables for your account**.
2. Under **User variables**, select **Path**, then choose **Edit**.
3. Choose **New**, type `C:\bin`, then choose **OK** in each window.

#### Or add C:\bin from PowerShell

```powershell
# Read ONLY the user Path. $env:Path would also include the system Path,
# and saving that copy would duplicate the system folders into your user Path.
$userPath = [Environment]::GetEnvironmentVariable("Path", "User")

# Save the user Path with C:\bin added at the end
#   "User"  change the user list, not the system list (no administrator rights needed)
[Environment]::SetEnvironmentVariable("Path", "$userPath;C:\bin", "User")
```

#### Check kubectl

Close PowerShell, open a new window, and run:

```powershell
# Ask kubectl for its own version only.
#   --client  do not contact any cluster (none is set up yet)
kubectl version --client
```

The output looks like this. Your numbers may differ.

```text
Client Version: v1.36.2-eks-1a2b3c4
Kustomize Version: v5.7.1
```

Kustomize is a helper built into kubectl, so you can ignore that line. Without `--client`, kubectl also tries to reach a cluster and prints a connection error. That error is normal at this stage.

---

### 4. Install eksctl

Installing eksctl means downloading a zip file from GitHub and unzipping `eksctl.exe` into a folder on `Path`. You already made that folder: `C:\bin`.

**Important:** The download is a zip file, not the program itself. Windows cannot run `eksctl.exe` while it is still inside the zip.

#### Step 1: Download the zip

```powershell
# Download the newest eksctl release for 64-bit Windows
#   -L   follow redirects. GitHub sends "latest" links to the real file, so -L is needed.
#   -O   save the file under its own name, eksctl_windows_amd64.zip
curl.exe -LO https://github.com/eksctl-io/eksctl/releases/latest/download/eksctl_windows_amd64.zip
```

For a Windows computer with an Arm processor, use `eksctl_windows_arm64.zip` instead.

#### Step 2: Check the file (optional)

eksctl publishes one checksum file for every download in a release.

```powershell
# Download the list of expected checksums
curl.exe -LO https://github.com/eksctl-io/eksctl/releases/latest/download/eksctl_checksums.txt

# Prints True if the zip's checksum matches its line in the list
(Get-FileHash -Algorithm SHA256 .\eksctl_windows_amd64.zip).Hash -eq ((Get-Content .\eksctl_checksums.txt) -match 'eksctl_Windows_amd64.zip' -split ' ')[0]
```

#### Step 3: Unzip into C:\bin

```powershell
# Take eksctl.exe out of the zip and put it in C:\bin
#   -DestinationPath  the folder to unzip into, already on Path
Expand-Archive -Path .\eksctl_windows_amd64.zip -DestinationPath C:\bin
```

#### Step 4: Check eksctl

```powershell
# Print the eksctl version, such as 0.215.0. It does not contact AWS.
eksctl version
```

Because `C:\bin` is already on `Path`, eksctl works without another `Path` change. Open a new PowerShell window only if you added `C:\bin` after the current window opened.

**Important:** AWS supports only the official GitHub download. Package managers such as Chocolatey, Scoop, and winget also offer eksctl, but AWS does not maintain those packages.

---

### 5. Putting it together

Both tools now run, but neither can do real work yet. Each one needs a file that you or another tool writes.

| File | Who writes it | Who reads it |
|:---|:---|:---|
| `C:\Users\<you>\.aws\credentials` | You, with `aws configure` (Lesson 22) | The AWS CLI and eksctl, to sign requests to AWS |
| `C:\Users\<you>\.kube\config` | `eksctl create cluster`, or `aws eks update-kubeconfig` | kubectl, to find the cluster and sign in |

#### Let's follow what happens when you first use both tools

1. You run `eksctl create cluster`. eksctl reads your AWS credentials.
2. eksctl asks AWS CloudFormation to build the VPC, IAM roles, and EKS cluster.
3. Amazon EKS starts the control plane and gives it an API server endpoint, a web address.
4. eksctl writes that endpoint into `C:\Users\<you>\.kube\config`.
5. You run `kubectl get nodes`. kubectl reads `C:\Users\<you>\.kube\config` to find the endpoint.
6. kubectl sends the request to the API server, which answers with the list of worker nodes.

If someone else built the cluster, step 4 never happens on your laptop. You run `aws eks update-kubeconfig --region us-west-2 --name my-cluster` to write the kubeconfig file yourself.

Before using eksctl, check which AWS identity your credentials belong to:

```powershell
# Ask AWS Security Token Service (STS) which AWS account and IAM user or role your credentials belong to.
# eksctl will create resources as this identity.
aws sts get-caller-identity
```

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "kubectl creates the EKS cluster." | eksctl, the AWS console, or the AWS CLI creates it. kubectl only manages what runs inside it. |
| "eksctl is part of kubectl." | They are separate programs, downloaded separately. eksctl only works with Amazon EKS. |
| "I changed `Path`, so this PowerShell window should find kubectl now." | A window reads `Path` only when it opens. Open a new window. |
| "Any kubectl version works with any cluster." | kubectl must be within one minor version of the cluster, such as 1.35 to 1.37 for a 1.36 kubectl. |
| "The AWS kubectl is a special AWS version." | It is identical to the upstream Kubernetes kubectl. |
| "Installing eksctl creates AWS resources." | Installing is free. Only commands such as `eksctl create cluster` create billable resources. |

---

### Test yourself

<details>
<summary>1. Which tool would you use to delete an EKS cluster, and which to list the pods in it?</summary>

eksctl deletes the cluster, with `eksctl delete cluster`. kubectl lists the pods, with `kubectl get pods`.

</details>

<details>
<summary>2. You add C:\bin to Path, but kubectl is still "not recognized". Name two likely causes.</summary>

The PowerShell window was opened before the change, so it still has the old `Path`. Or `kubectl.exe` is not in `C:\bin`, for example because it is still in the Downloads folder.

</details>

<details>
<summary>3. Why does kubectl version without --client print an error right after install?</summary>

Without `--client`, kubectl also asks a cluster for its version. No kubeconfig file exists yet, so kubectl has no cluster to ask.

</details>

<details>
<summary>4. Your cluster runs Kubernetes 1.35. Which kubectl versions are supported?</summary>

1.34, 1.35, and 1.36, because kubectl must be within one minor version of the cluster.

</details>

You should be able to explain these without looking:

- What kubectl talks to, and what eksctl talks to.
- How Windows uses `Path` to find `kubectl.exe`.
- Which file kubectl reads to find a cluster, and which commands write it.

---

### Practical notes

#### Versions

- Upgrade kubectl when you upgrade a cluster. Otherwise it can fall outside the one-minor-version range.
- If you manage clusters on different versions, keep one kubectl in the middle of the range, or several kubectl files with different names.
- eksctl releases often. Download it again from the same link to update it.

#### Security

- Download only from the AWS S3 links and the official `eksctl-io` GitHub releases. Check the checksum when you can.
- eksctl acts with your AWS credentials. It needs wide rights, including AWS CloudFormation, EC2, IAM, and EKS access.
- The kubeconfig file lets anyone with your AWS credentials reach your clusters. Never copy it to a shared folder.

#### Pitfalls

- In Windows PowerShell 5.1, `curl` without `.exe` runs `Invoke-WebRequest`, which does not accept `-O`. Always type `curl.exe`.
- Forgetting `-L` on the GitHub link saves a tiny redirect page instead of the zip.

---

## My notes / practice

These tasks install tools on your laptop only. They create nothing in AWS and cost nothing.

- [ ] Install kubectl into `C:\bin`, check its checksum, and run `kubectl version --client`.
- [ ] Add `C:\bin` to your user `Path` from PowerShell. Run `kubectl version --client` in the old window, then in a new window, and explain the difference.
- [ ] Install eksctl into `C:\bin` and run `eksctl version`.
- [ ] Run `aws sts get-caller-identity` and note which IAM identity eksctl would use.
- [ ] Run `Test-Path $HOME\.kube\config`. It prints `False` until a later lesson connects kubectl to a cluster.

Cleanup, only if you want to remove the tools (later lessons use them):

```powershell
# Delete both tools and the downloaded files
Remove-Item C:\bin\kubectl.exe, C:\bin\eksctl.exe
Remove-Item .\eksctl_windows_amd64.zip, .\eksctl_checksums.txt, .\kubectl.exe.sha256 -ErrorAction SilentlyContinue

# Remove C:\bin from your user Path
$userPath = [Environment]::GetEnvironmentVariable("Path", "User")
[Environment]::SetEnvironmentVariable("Path", (($userPath -split ';') -ne 'C:\bin' -join ';'), "User")
```

---

| Previous | Course | Next |
|:---|:---:|---:|
| Lesson 23 (notes not written yet) | [Course index](../README.md) | [Pods, Services, and Nodes →](25-pods-services-and-nodes.md) |
