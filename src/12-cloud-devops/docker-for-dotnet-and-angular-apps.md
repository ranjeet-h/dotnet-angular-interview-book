# Docker for .NET and Angular apps

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A new developer joins your team. They need two days to install the right SDK, Node, SQL Server and Redis. Their app still behaves differently from yours.

Then the API goes to the test server. It fails, because the server has a different runtime version. Everyone says, "But it works on my machine."

Docker packs the app with everything it needs to run. The same package runs on your laptop, on the test server and in Azure.

## The idea in plain words

Think of a tiffin box.

- The recipe on paper is the **Dockerfile**.
- The packed and sealed tiffin is the **image**.
- An opened tiffin that someone is eating is a **container**. You can pack many same tiffins from one recipe.
- The central kitchen shelf where tiffins are kept is the **registry**.
- The person who eats does not need a kitchen. Everything is in the box.

An **image** is a read-only package with your app, its runtime and its files. A **container** is a running copy of an image. A **registry** stores images, such as Docker Hub or Azure Container Registry (ACR).

## How it works

1. You write a **Dockerfile**. It is a text file with the build steps.
2. `docker build` runs the steps and makes an image. Steps that change files add a **layer**. A layer is a saved set of file changes.
3. Docker keeps the layers in a cache. If a step and its input did not change, Docker uses the saved layer.
4. `docker push` sends the image to a registry.
5. The server pulls the image and starts a container with `docker run`.

A container is not a virtual machine. A virtual machine has its own full operating system. Containers share the **kernel** of the host. The kernel is the core of the operating system. So containers are small and start fast.

A **multi-stage build** uses one image to build and another to run:

```mermaid
flowchart LR
    S[Source code] --> B[Stage 1: SDK image<br/>restore and publish]
    B -->|copy only the output| R[Stage 2: runtime image]
    R --> I[Small final image]
    I --> G[(Registry: ACR)]
    G --> A[App Service, Container Apps or AKS]
```

The SDK and the source code stay in stage 1. The final image is smaller and safer.

## Code you would write at work

A Dockerfile for an ASP.NET Core API:

```dockerfile
# Stage 1: build
FROM mcr.microsoft.com/dotnet/sdk:10.0 AS build
WORKDIR /src
# Copy only the project file first. Restore is cached until packages change.
COPY Shop.Api/Shop.Api.csproj Shop.Api/
RUN dotnet restore Shop.Api/Shop.Api.csproj
COPY . .
RUN dotnet publish Shop.Api/Shop.Api.csproj -c Release -o /app --no-restore

# Stage 2: run
FROM mcr.microsoft.com/dotnet/aspnet:10.0
WORKDIR /app
COPY --from=build /app .
USER $APP_UID
EXPOSE 8080
ENTRYPOINT ["dotnet", "Shop.Api.dll"]
```

`USER $APP_UID` runs the app as a normal user, not as root. The .NET 8 and later images have this user ready. They also listen on port **8080** by default.

A Dockerfile for an Angular app. The final image has only nginx and static files:

```dockerfile
FROM node:24-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginxinc/nginx-unprivileged:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
# "browser" folder: apps that use the newer Angular application builder
COPY --from=build /app/dist/shop-web/browser /usr/share/nginx/html
EXPOSE 8080
```

The nginx file must send unknown paths to `index.html`. If not, a refresh on `/orders/5` gives a 404:

```nginx
server {
  listen 8080;
  root /usr/share/nginx/html;

  location /api/ {
    proxy_pass http://api:8080;            # "api" is the service name in compose
  }
  location / {
    try_files $uri $uri/ /index.html;      # let the Angular router handle the path
  }
  location = /index.html {
    add_header Cache-Control "no-cache";   # users get the new version after a deploy
  }
}
```

A `.dockerignore` file keeps the build fast and secrets out:

```text
**/bin
**/obj
**/node_modules
**/dist
.git
**/appsettings.Local.json
```

**Docker Compose** starts many containers with one command. It is very useful on a developer machine:

```yaml
# compose.yaml, start with: docker compose up --build
services:
  db:
    image: mcr.microsoft.com/mssql/server:2022-latest
    environment:
      ACCEPT_EULA: "Y"
      MSSQL_SA_PASSWORD: ${SA_PASSWORD}     # comes from a local .env file, not from Git
    volumes:
      - sqldata:/var/opt/mssql              # data stays when the container is removed
    healthcheck:
      test: /opt/mssql-tools18/bin/sqlcmd -C -S localhost -U sa -P "$$MSSQL_SA_PASSWORD" -Q "SELECT 1"
      interval: 10s
      retries: 10
  api:
    build: ./api
    environment:
      ConnectionStrings__Default: "Server=db;Database=Shop;User Id=sa;Password=${SA_PASSWORD};TrustServerCertificate=true"
    depends_on:
      db:
        condition: service_healthy          # wait until SQL Server answers
  web:
    build: ./web
    ports: ["4200:8080"]                    # host port : container port
volumes:
  sqldata:
```

`ConnectionStrings__Default` uses two underscores. .NET reads this as `ConnectionStrings:Default`. The `sa` user is fine only on your own machine.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | Only **Windows containers**, with images such as `mcr.microsoft.com/dotnet/framework/aspnet:4.8`. The images are large and need a Windows host. | "It is possible, but Linux containers need modern .NET. That was one reason to migrate." |
| .NET Core 2.1 to .NET 7 | Linux and Windows images. ASP.NET Core images use port 80. | "We set the port with `ASPNETCORE_URLS`." |
| .NET 8 and later | Default port is 8080. The images include a non-root user called `app`. | "After the upgrade to .NET 8, we had to change the port mapping from 80 to 8080." |
| .NET SDK container publish | Recent SDKs can build an image without a Dockerfile: `dotnet publish /t:PublishContainer`. | "For a simple API, the SDK can make the image by itself." |
| Angular | Before the application builder: `dist/<name>`. With it: `dist/<name>/browser`. | "An empty nginx page after an upgrade was the new `browser` folder." |

## Interview questions

### Q1. What is the difference between an image and a container?

**Say this first:** An image is a read-only package with the app and everything it needs. A container is a running copy of that image. From one image, I can start many containers.

<details>
<summary>Deeper answer</summary>

A .NET way to say it: the image is like a class, and the container is like an object.

When a container starts, Docker adds a thin writable layer on top. Files you write there are lost when the container is removed. To keep data, use a **volume**. A volume is storage that lives outside the container.

</details>

**Follow-ups:**
- What happens to log files written inside a container?
- How do you see running containers?

**Avoid saying:** "A container is a small virtual machine." It shares the host kernel. It does not boot its own operating system.

### Q2. How is a container different from a virtual machine?

**Say this first:** A virtual machine has its own full operating system. A container shares the host's kernel and has only the app and its files. So containers start in seconds and use less memory.

<details>
<summary>Deeper answer</summary>

| | Virtual machine | Container |
| --- | --- | --- |
| Operating system | Full copy for each | Shared kernel |
| Start time | Minutes | Seconds |
| Size | Many GB | Often about 100 to 300 MB for a .NET API |
| Isolation | Stronger | Good, but weaker |

In Azure, containers usually run on virtual machines. You often use both.

</details>

**Follow-ups:**
- Can a Linux container run on Windows?
- Which one is safer for code you do not trust?

**Avoid saying:** "Containers replace virtual machines." They work at different levels.

### Q3. What is a multi-stage build, and why use it?

**Say this first:** It is a Dockerfile with more than one `FROM`. The first stage has the SDK and builds the app. The last stage has only the runtime and the published files. The final image is small and has fewer things to attack.

<details>
<summary>Deeper answer</summary>

The .NET SDK image is several times larger than the ASP.NET runtime image. Production does not need the compiler, the source code or test tools.

You can go smaller with **Alpine** or **chiseled** images. Chiseled images have no shell and no package manager. This is safer, but you cannot open a shell inside them to debug.

</details>

**Follow-ups:**
- What does `COPY --from=build` do?
- How do you debug a container that has no shell?

**Avoid saying:** "I copy my local `bin` folder into the image." Then the image depends on your machine.

### Q4. Why do you copy the csproj file first, and the code later?

**Say this first:** It is for the layer cache. Packages change rarely, but code changes often. If I copy the `.csproj` and restore first, Docker can reuse that layer when only the code changes.

<details>
<summary>Deeper answer</summary>

When one layer changes, Docker runs all later steps again. So put steps that rarely change at the top. The same idea works for Angular: copy `package.json` and `package-lock.json`, run `npm ci`, then copy the code.

With many projects in one solution, copy every `.csproj` first. Also copy `Directory.Packages.props` and `nuget.config` if you have them.

</details>

**Follow-ups:**
- Why is the cache often empty on a build agent?
- What does `.dockerignore` do for the cache?

**Avoid saying:** "The order does not matter, the result is the same." The image may be the same, but the build is much slower.

### Q5. How do you pass configuration and secrets to a container?

**Say this first:** I pass settings as environment variables. .NET reads them after `appsettings.json`, so they win. In Azure, secrets come from Key Vault with a managed identity. I never put secrets in the image.

<details>
<summary>Deeper answer</summary>

Anyone who can pull the image can read its files and its `ENV` values. Even a file deleted in a later layer is still in the older layer.

If the **build** needs a secret, such as a private feed token, use a BuildKit secret:

```dockerfile
RUN --mount=type=secret,id=nugetconfig,target=/root/.nuget/NuGet/NuGet.Config \
    dotnet restore Shop.Api/Shop.Api.csproj
```

The secret is available only while that line runs. It is not saved in a layer.

Angular runs in the browser, so it has no server environment variables. Load a small `config.json` when the app starts, and create that file when the container starts.

</details>

**Follow-ups:**
- How do you write `Jwt:Issuer` as an environment variable?
- Why is `ARG` not safe for secrets?

**Avoid saying:** "I put the password in the Dockerfile with `ENV`." It is visible with `docker inspect`.

### Q6. How do containers talk to each other?

**Say this first:** Containers on the same Docker network use the service name as the host name. In Compose, the API reaches SQL Server with `Server=db`. Inside a container, `localhost` means the container itself.

<details>
<summary>Deeper answer</summary>

Compose creates one network for the project. Ports inside that network are open to the other containers. The `ports` setting is only needed to reach a container from your own machine.

A browser is outside this network. So Angular code cannot call `http://api:8080`. It must call a public address, or nginx must forward `/api`.

</details>

**Follow-ups:**
- What does `-p 5000:8080` mean?
- The API cannot connect to the database on `localhost`. Why?

**Avoid saying:** "I use the container's IP address." It changes when the container starts again.

### Q7. What is the difference between CMD and ENTRYPOINT?

**Say this first:** `ENTRYPOINT` is the program that always runs. `CMD` gives default arguments, or a default command, that I can replace in `docker run`. For a .NET API, I use `ENTRYPOINT ["dotnet", "Shop.Api.dll"]`.

<details>
<summary>Deeper answer</summary>

Use the form with square brackets. It is called **exec form**. The app is then the main process and gets the stop signal. ASP.NET Core can finish the current requests before it stops.

With the form without brackets, a shell starts first. The signal may not reach your app, and Docker kills it after a wait.

Two related pairs: `RUN` works at build time, but `CMD` works at start. `COPY` only copies files. `ADD` can also download a URL or open a tar file, so prefer `COPY`.

</details>

**Follow-ups:**
- What happens when you run `docker stop`?
- Can you use both in one Dockerfile?

**Avoid saying:** "They are the same." `docker run image something` replaces `CMD`, not `ENTRYPOINT`.

### Q8. How do you make a Docker image smaller and safer?

**Say this first:** I use a multi-stage build, a small base image and a `.dockerignore` file. I run as a non-root user. I scan the image for known problems and rebuild it often to get security updates.

<details>
<summary>Deeper answer</summary>

- Use a fixed version tag, such as `10.0`, not `latest`.
- Tag your own images with the build number or commit ID, so you can roll back.
- Join related `RUN` commands and clean up in the same line.
- Scan with a tool such as Microsoft Defender for Containers or Trivy.
- Rebuild even when your code did not change. The base image gets fixes each month.

</details>

**Follow-ups:**
- Why is `latest` a bad tag for production?
- Why should a container not run as root?

**Avoid saying:** "Containers are isolated, so security is not a problem." A container that runs as root is a bigger risk if someone breaks out.

### Q9. Can you put a .NET Framework 4.x app in Docker?

**Say this first:** Yes, but only in Windows containers. The images are large and need a Windows host. It helps to move an old app without code changes, but Linux containers need modern .NET.

<details>
<summary>Deeper answer</summary>

```dockerfile
# Needs a Windows host that matches the image version
FROM mcr.microsoft.com/dotnet/framework/aspnet:4.8
WORKDIR /inetpub/wwwroot
COPY publish/ .
```

Things to check first: Windows authentication, files saved on the local disk, session in memory, COM components and scheduled tasks. An app on 4.6.1 will normally run on the 4.8 image, but test it well.

For many teams, Azure App Service on Windows is an easier home for such an app.

</details>

**Follow-ups:**
- What must change before the app can run on Linux?
- How do you keep session data when you have two containers?

**Avoid saying:** "Docker can run any app on Linux." .NET Framework needs Windows.

### Q10. A container stops right after it starts. How do you debug it?

**Say this first:** I check the logs with `docker logs`, then the exit code with `docker ps -a`. Most of the time, a setting is missing or the app cannot reach the database. I can also open a shell in the image to look at the files.

<details>
<summary>Deeper answer</summary>

```bash
docker ps -a                       # see stopped containers and exit codes
docker logs shop-api               # read the error
docker inspect shop-api            # check environment variables and mounts
docker run -it --entrypoint sh shop-api:123   # look inside the image
```

A container lives only as long as its main process. If the process ends, the container stops. Exit code 137 means the process was killed, often because it used too much memory.

</details>

**Follow-ups:**
- What does exit code 137 tell you?
- How do you set a memory limit?

**Avoid saying:** "I restart it until it works." Read the log first.

## Mistakes in real projects

1. **Using `localhost` in the connection string.** The API looks for SQL Server inside its own container. Fix: use the service name, such as `db`.
2. **Port 80 after moving to .NET 8.** The container runs, but nothing answers. Fix: map to 8080, or set `ASPNETCORE_HTTP_PORTS`.
3. **Saving uploads inside the container.** Files vanish at the next deploy. Fix: use Azure Blob Storage or a volume.
4. **No `.dockerignore`.** Local `bin` and `obj` folders go into the build and cause strange errors. Fix: add the file on day one.
5. **Data Protection keys kept inside the container.** ASP.NET Core uses these keys to protect cookies. After a restart, everyone is signed out. Fix: store the keys in Blob Storage or Redis.

## Compare with

| | Docker | Docker Compose | Kubernetes |
| --- | --- | --- | --- |
| Job | Build and run one container | Run many containers on one machine | Run many containers on many machines |
| Restarts and scaling | Basic | Basic | Automatic |
| Best use | Packing the app | Local development and tests | Large production systems |

## Where I used this

- Did you use Docker for production, or only for local work and tests? Both are fine to say.
- Which app would you put in a container first in your project? What blocks the others?
- Tell one story of a container problem: a port, a path or a connection string.
- How did you make the image smaller or the build faster?

## Remember this

- Dockerfile makes an image. An image runs as a container. A registry stores images.
- Multi-stage: build with the SDK image, run with the runtime image.
- Copy project files first, then code, so restore stays in the cache.
- .NET 8 and later images listen on 8080 and have a non-root user.
- .NET Framework needs Windows containers. Modern .NET runs on Linux.
