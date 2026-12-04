# README skeleton

Copy the block below and fill it from the project. Every `TODO` is a question for Gurpreet or a fact still to be read from the code. Delete a section only if it truly does not apply, and never delete "Known gaps".

Angle brackets mark what to replace. Nothing in the skeleton is a real fact about any project.

````markdown
# <Project name>

<What it does> for <which specific user>, so that <the outcome they get>.

<!-- DEMO: a GIF or screenshot of the main flow, 10 to 20 seconds, under 5 MB.
     TODO (Gurpreet): record <the exact flow to show> and save it as docs/demo.gif -->
![Demo of <the main flow>](docs/demo.gif)

**Live:** <https://…> (the first request can take up to <measured time> while the server wakes)
<!-- or: **Live:** Not deployed. Run it locally with the steps below. -->

## What it does

- <A thing a user can do today>
- <A thing a user can do today>
- <A thing a user can do today>

## Stack

| Layer | Tools |
|---|---|
| Frontend | <only what package.json shows> |
| Backend | <only what the manifests show> |
| Data | <database, vector store> |
| AI | <providers and how they are used, e.g. fallback order> |
| Deploy and CI | <hosts, CI> |

## Architecture

```mermaid
flowchart LR
  %% Draw from the code with /docs-kit:architecture-diagram
  user([User]) --> web[Frontend]
  web --> api[API]
  api --> db[(Database)]
```

<Two or three sentences: how a request flows, and the one design choice worth knowing.>

## Setup

Prerequisites: <runtime and version>, <database>, <anything else>.

1. Clone and enter the project.
   ```
   git clone <repo URL>
   cd <folder>
   ```
2. Install dependencies.
   ```
   <the real install command>
   ```
3. Create `.env` from the example and fill in the values.
   ```
   <copy command for .env.example>
   ```
   | Variable | What it is | Where to get it |
   |---|---|---|
   | `<NAME>` | <purpose> | <source> |
4. Set up the database.
   ```
   <the real migration or seed command>
   ```
5. Run it.
   ```
   <the real run command>
   ```
6. Run the tests.
   ```
   <the real test command>
   ```

<If there is an offline or demo mode, say how to turn it on here.>

## Results

| What was measured | Result | How | Evidence |
|---|---|---|---|
| <e.g. golden-set questions answered with a correct citation> | <N of M> | <method, date, machine> | [<file>](<relative path>) |

<Leave this section out, and say so under Known gaps, if nothing has been measured yet.>

## Known gaps

- <What does not work yet>
- <What was not measured>
- <What was cut and why>

## Team

| Name | Role | Built |
|---|---|---|
| <Name> ([GitHub](<url>)) | <role> | <the parts this person built> |

## License

<Licence name, or "No licence chosen yet".>
````
