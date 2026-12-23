# Kubernetes basics

> Type: A · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

Your company has 20 small services. Each one runs in three containers. At 2 AM, one server stops. Nine containers die with it.

Someone must wake up, find free servers and start the containers again. During a sale, someone must also add more containers by hand, then remove them later.

Kubernetes does this work. You say, "I want three copies of the order API." It keeps three copies running, day and night.

## The idea in plain words

Think of the manager of a big wedding hall.

- You tell the manager, "Keep 10 waiters at the food counter." You do not say which waiter stands where.
- One waiter falls sick. The manager sends another one.
- More guests come. The manager adds waiters.
- Guests ask at the counter. They do not need any waiter's name.

The manager is Kubernetes. The waiters are **pods**. The counter is a **Service**.

**Kubernetes** (also called K8s) is a system that runs and looks after containers on many machines. You describe the **desired state**, which means how things should be. Kubernetes keeps working to match it.

## How it works

A **cluster** is a group of machines run by Kubernetes. It has two sides:

- **Control plane.** The brain. It stores the desired state and decides where things run. In Azure Kubernetes Service (AKS), Microsoft manages this part.
- **Nodes.** The machines that run your containers.

The main objects you should know:

| Object | What it does |
| --- | --- |
| Pod | The smallest unit. One container, or a few that must stay together |
| Deployment | Keeps the right number of pods and handles updates |
| Service | Gives a fixed name and address to a changing group of pods |
| Ingress or Gateway | Sends web traffic from outside to the right Service |
| ConfigMap | Holds normal settings |
| Secret | Holds sensitive settings |
| Namespace | Splits one cluster into named areas |
| HPA | Adds or removes pods by load (Horizontal Pod Autoscaler) |

What happens when you deploy:

1. You run `kubectl apply -f api.yaml`. `kubectl` is the command line tool for Kubernetes.
2. The control plane saves the desired state: three pods of `shop-api:124`.
3. The **scheduler** picks a node for each pod.
4. The **kubelet**, a small agent on each node, pulls the image and starts the container.
5. The **readiness probe** passes. A probe is a small health check. The Service now sends traffic to the pod.
6. If a pod dies, the Deployment sees two pods, not three. It creates a new one.

```mermaid
flowchart LR
    U[User] --> I[Ingress or Gateway]
    I -->|"/api"| S1[Service: api]
    I -->|"/"| S2[Service: web]
    S1 --> P1[Pod api 1]
    S1 --> P2[Pod api 2]
    S1 --> P3[Pod api 3]
    S2 --> W1[Pod web 1]
    P1 --> DB[(Azure SQL)]
    P2 --> DB
    P3 --> DB
```

## Code you would write at work

A Deployment for an ASP.NET Core API:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
spec:
  replicas: 3
  selector:
    matchLabels: { app: api }        # must match the pod labels below
  template:
    metadata:
      labels: { app: api }
    spec:
      containers:
      - name: api
        image: shopacr.azurecr.io/shop-api:124   # exact tag, never latest
        ports:
        - containerPort: 8080
        envFrom:
        - configMapRef: { name: api-config }     # normal settings
        env:
        - name: ConnectionStrings__Default
          valueFrom:
            secretKeyRef: { name: api-secrets, key: db }
        resources:
          requests: { cpu: 100m, memory: 256Mi } # used to choose a node
          limits: { memory: 512Mi }              # above this, the pod is killed
        readinessProbe:                          # fail: no traffic
          httpGet: { path: /health/ready, port: 8080 }
        livenessProbe:                           # fail: restart
          httpGet: { path: /health/live, port: 8080 }
          initialDelaySeconds: 10
```

A Service in front of the pods:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: api            # other pods call http://api
spec:
  selector: { app: api }
  ports:
  - port: 80
    targetPort: 8080   # the port inside the container
```

The two health endpoints in the API:

```csharp
// Program.cs, ASP.NET Core 6 and later
builder.Services.AddHealthChecks()
    .AddDbContextCheck<AppDbContext>(tags: new[] { "ready" });
    // from Microsoft.Extensions.Diagnostics.HealthChecks.EntityFrameworkCore

var app = builder.Build();

// Live: is the process alive? It must not check the database.
app.MapHealthChecks("/health/live", new HealthCheckOptions { Predicate = _ => false });

// Ready: can this pod serve users now?
app.MapHealthChecks("/health/ready", new HealthCheckOptions
{
    Predicate = check => check.Tags.Contains("ready")
});
```

`HealthCheckOptions` needs `using Microsoft.AspNetCore.Diagnostics.HealthChecks;`.

Scale by CPU use:

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: api
spec:
  scaleTargetRef: { apiVersion: apps/v1, kind: Deployment, name: api }
  minReplicas: 3
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target: { type: Utilization, averageUtilization: 70 }  # percent of the request
```

Commands you will use often:

```bash
kubectl get pods -n shop                 # what is running
kubectl describe pod api-7d9f -n shop    # events: why it does not start
kubectl logs api-7d9f -n shop --previous # logs from before the last crash
kubectl rollout status deployment/api -n shop
kubectl rollout undo deployment/api -n shop      # go back to the last version
kubectl port-forward svc/api 5000:80 -n shop     # reach it from your laptop
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | Needs Windows containers on Windows nodes. AKS supports Windows node pools. | "It works, but images are large. For old apps, App Service is often easier." |
| .NET Core 2.1 to .NET 7 | Linux containers on port 80. Health checks are built in from ASP.NET Core 2.2. | "We used Linux nodes and the built-in health checks." |
| .NET 8 and later | The container port is 8080, and the image has a non-root user. | "We changed `targetPort` to 8080 after the upgrade." |
| Kubernetes 1.24 and later | Docker Engine is no longer the built-in runtime. Clusters use containerd or a similar one. | "Images made with Docker still work. Only the runtime inside the node changed." |
| Ingress and Gateway API | Ingress still works but gets no new features. Gateway API is the newer way. The popular ingress-nginx controller was retired in March 2026. | "For a new cluster, I would look at Gateway API first." |

## Interview questions

### Q1. What is Kubernetes, and why do we need it when we have Docker?

**Say this first:** Docker builds and runs containers. Kubernetes manages many containers on many machines. It restarts failed ones, scales them, sends traffic to them and updates them with little or no downtime.

<details>
<summary>Deeper answer</summary>

With one server and two containers, Docker Compose is enough. With 20 services on several servers, you need answers to harder questions. Where does each container run? What if a server dies? How do services find each other? Kubernetes answers these.

They work together. You build an image with Docker, and Kubernetes runs it.

</details>

**Follow-ups:**
- When would you not use Kubernetes?
- What does Kubernetes use to run containers now?

**Avoid saying:** "Kubernetes replaces Docker." You still need to build images.

### Q2. What is the difference between a pod, a Deployment and a Service?

**Say this first:** A pod runs my container. A Deployment keeps the right number of pods and does updates. A Service gives those pods one fixed name, because pods and their IP addresses change all the time.

<details>
<summary>Deeper answer</summary>

You rarely create a pod directly. If a pod that you made by hand is deleted, nothing brings it back.

A Deployment creates a **ReplicaSet**, and the ReplicaSet creates the pods. Each new version gets a new ReplicaSet. Rollback is easy because the old ReplicaSet is still there with zero pods.

A Service finds its pods by **labels**. If the labels do not match, the Service has no pods and calls fail.

</details>

**Follow-ups:**
- What is a ReplicaSet?
- When do you put two containers in one pod?

**Avoid saying:** "A pod is a container." A pod can hold more than one container. They share the network.

### Q3. What are liveness, readiness and startup probes?

**Say this first:** The liveness probe asks, "Is the app alive?" If it fails, Kubernetes restarts the container. The readiness probe asks, "Can it take traffic?" If it fails, the pod gets no traffic. The startup probe gives slow apps time to start.

<details>
<summary>Deeper answer</summary>

Do not check the database in the liveness probe. If the database is slow for one minute, all pods fail at once. Kubernetes restarts all of them, and this makes the problem bigger.

Check the database in readiness only with care. If all pods share one database and it is down, all pods become not ready. Users then get an error from the ingress, not from your app. Some teams accept this. Others keep readiness light.

</details>

**Follow-ups:**
- What happens to a deployment when readiness never passes?
- How do you add health checks in ASP.NET Core?

**Avoid saying:** "I use the same URL for both." A database problem then restarts healthy pods.

### Q4. How does Kubernetes update an app with no downtime?

**Say this first:** It does a rolling update. It starts a new pod, waits until it is ready, then stops an old one. It repeats this until all pods are new. If the new pods never become ready, the old ones keep serving.

<details>
<summary>Deeper answer</summary>

Two settings control the speed:

- `maxSurge`: how many extra pods can run during the update.
- `maxUnavailable`: how many pods can be missing during the update.

When a pod stops, Kubernetes sends a stop signal called **SIGTERM**. ASP.NET Core stops taking new work and finishes current requests. The default wait is 30 seconds. After that, the process is killed.

For a short time, old and new versions run together. So the database and the API contracts must work with both.

</details>

**Follow-ups:**
- How do you roll back?
- How would you do a canary release?

**Avoid saying:** "It stops all old pods and starts new ones." That is the `Recreate` strategy. It causes downtime.

### Q5. What are requests and limits?

**Say this first:** A request is what the pod is promised, and the scheduler uses it to pick a node. A limit is the most it can use. Above the memory limit, the container is killed. Above the CPU limit, it only becomes slower.

<details>
<summary>Deeper answer</summary>

`100m` CPU means one tenth of a CPU core. `256Mi` means 256 mebibytes of memory.

If memory goes over the limit, you see `OOMKilled` and exit code 137. The .NET garbage collector knows the container's memory limit and tries to stay below it. If the app still grows, look for a memory leak before you raise the limit.

With no requests, the scheduler may put too many pods on one node. Then all of them become slow.

</details>

**Follow-ups:**
- How do you choose the right numbers?
- Why do some teams set no CPU limit?

**Avoid saying:** "I set the limits very high to be safe." One bad pod can then hurt the others on the node.

### Q6. How do you manage configuration and secrets in Kubernetes?

**Say this first:** Normal settings go in a ConfigMap, and sensitive ones go in a Secret. The pod gets them as environment variables or files. In AKS, I prefer Azure Key Vault with a workload identity.

<details>
<summary>Deeper answer</summary>

A Kubernetes Secret is only **base64** text by default. Base64 is a way to write data as text. It is not encryption. Anyone who can read the Secret can read the value. So limit access with roles, and do not commit Secret files to Git.

**Workload identity** gives a pod an Azure identity. The app can then read Key Vault or connect to Azure SQL with no password.

Environment variables do not change in a running pod. After you change a ConfigMap, restart the pods with `kubectl rollout restart deployment/api`.

</details>

**Follow-ups:**
- How does `ConnectionStrings__Default` reach your .NET code?
- How do you rotate a secret?

**Avoid saying:** "Secrets are encrypted, so they are safe in Git." Base64 can be read by anyone.

### Q7. What types of Services are there, and what is an Ingress?

**Say this first:** ClusterIP is the default and works only inside the cluster. NodePort opens a port on each node. LoadBalancer creates a cloud load balancer. An Ingress sends HTTP traffic to many Services by host name or path.

<details>
<summary>Deeper answer</summary>

If you use a LoadBalancer for each of 20 services, you pay for and manage 20 public addresses. With an Ingress, one address serves all: `/api` goes to the API and `/` goes to Angular. TLS certificates are also handled in one place.

An Ingress object is only a set of rules. You also need an **ingress controller**, the program that reads the rules and moves the traffic. The **Gateway API** is the newer standard for the same job.

</details>

**Follow-ups:**
- Where does HTTPS end?
- How do two services call each other inside the cluster?

**Avoid saying:** "Pods call each other by IP address." Use the Service name. Pod addresses change.

### Q8. A pod is not running. How do you find the reason?

**Say this first:** I run `kubectl get pods` to see the status. Then `kubectl describe pod` shows the events, and `kubectl logs` shows the app's error. The status name usually tells me where to look.

<details>
<summary>Deeper answer</summary>

| Status | Usual reason | What to check |
| --- | --- | --- |
| `ImagePullBackOff` | Wrong image name or tag, or no access to the registry | Image name, ACR rights |
| `CrashLoopBackOff` | The app starts, then stops, again and again | `kubectl logs --previous`, settings |
| `Pending` | No node has enough free CPU or memory | Requests, node count |
| `OOMKilled` | Used more memory than the limit | Memory leak, limit |
| `Running` but not ready | The readiness probe fails | Probe path, port, database |

</details>

**Follow-ups:**
- What does the `--previous` flag do?
- The pod is ready, but the Service does not answer. What do you check?

**Avoid saying:** "I delete the pod and hope." A new pod will fail the same way.

### Q9. What must change in a .NET app before it runs on Kubernetes?

**Say this first:** It must be stateless, because any pod can stop at any time. Session, files and keys must live outside the pod. It also needs health endpoints, logs to the console and settings from environment variables.

<details>
<summary>Deeper answer</summary>

- **Session and cache:** use Redis, not memory.
- **Files:** use Azure Blob Storage.
- **Data Protection keys:** share them between pods, or cookies from one pod fail on another.
- **SignalR:** use Azure SignalR Service, or a Redis backplane with sticky sessions. Sticky means a user stays on the same pod.
- **Background jobs:** three pods means the job runs three times. Use a lock, a queue or a CronJob.
- **Migrations:** run them as one separate Job, not at the start of each pod.

</details>

**Follow-ups:**
- What is the difference between a Job and a CronJob?
- Where do your logs go?

**Avoid saying:** "It runs in Docker, so it is ready for Kubernetes." One container hides these problems. Three pods show them.

### Q10. When would you choose AKS, and when App Service or Container Apps?

**Say this first:** For a few web apps, I choose App Service. It is simple. For containers with scaling but no cluster work, I choose Azure Container Apps. I choose AKS when we have many services and a team that can run Kubernetes.

<details>
<summary>Deeper answer</summary>

| | App Service | Container Apps | AKS |
| --- | --- | --- | --- |
| Work for your team | Low | Low to medium | High |
| Control | Low | Medium | Full |
| Scale to zero | No | Yes | With extra tools |
| Good for | Web apps and APIs | Small services and event-driven work | Large systems with special needs |

Kubernetes needs regular version upgrades, network knowledge and monitoring. This cost is real, even when Microsoft manages the control plane.

</details>

**Follow-ups:**
- What does Microsoft manage in AKS, and what do you manage?
- Your team has three developers. Would you use AKS?

**Avoid saying:** "Kubernetes is the best for all apps." For a small team, it can be too much work.

## Mistakes in real projects

1. **The database in the liveness probe.** A slow database restarts every pod. Fix: liveness checks only the process.
2. **The `latest` tag.** Pods may run different code, and rollback is not clear. Fix: use the build number as the tag.
3. **No resource requests.** Nodes get too full and everything is slow. Fix: measure, then set requests and a memory limit.
4. **A scheduled task inside the API.** With three pods, customers get three emails. Fix: use a CronJob or a queue.
5. **Secret files in Git.** Base64 hides nothing. Fix: use Key Vault with workload identity.

## Compare with

| | Kubernetes | Docker Compose | Azure App Service |
| --- | --- | --- | --- |
| Runs on | Many machines | One machine | Machines managed by Azure |
| Restarts failed apps | Yes | Basic restart rule | Yes |
| Auto scaling | Pods and nodes | No | Yes, in higher tiers |
| Learning needed | High | Low | Low |
| Best use | Many services | Local development | Web apps and APIs |

## Where I used this

- Did you deploy to Kubernetes yourself, or did another team own the cluster? Say your real part.
- If you have not used it, which app in your project would need it, and which would not?
- Tell one story of a pod or container that did not start. How did you find the reason?
- What state does your current app keep in memory or on disk? How would you move it out?

## Remember this

- You describe the desired state. Kubernetes keeps working to match it.
- Pod runs the container. Deployment keeps the count. Service gives a fixed name.
- Liveness fails: restart. Readiness fails: no traffic.
- Secrets are base64, not encrypted by default. Prefer Key Vault.
- Keep pods stateless: session, files and keys live outside.
