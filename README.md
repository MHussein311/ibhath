# Ibhath (ابحث) - Arabic PDF Search Engine

![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)
![Status: Development](https://img.shields.io/badge/status-development-orange.svg)

A powerful, multi-tenant search tool designed to perform deep, diacritics-agnostic searches inside scanned Arabic PDF documents. This project leverages a microservice architecture, modern DevOps practices, and advanced OCR fine-tuning to solve the challenge of accessing information locked within non-digital course materials.

## About The Project

In many educational institutions, a vast amount of knowledge is stored in scanned PDFs, which are essentially images of text. Standard search tools (like Ctrl+F) are ineffective on these files. The "Ibhath" project addresses this by creating a pipeline that:
1.  Ingests scanned PDF files.
2.  Uses Optical Character Recognition (OCR) to extract the Arabic text.
3.  Indexes the text in a powerful search engine.
4.  Provides a clean web interface for users to upload and search their documents securely.

A key feature is its **diacritics-agnostic** search, allowing users to find "مكتب" even if the text in the document is "مَكْتَب".

## Core Features

-   **Secure Multi-User Architecture**: Users can register, log in, and only search within the documents they have uploaded.
-   **PDF Upload & Storage**: Seamless file uploads stored securely in AWS S3.
-   **Asynchronous OCR Processing**: A decoupled worker service handles resource-intensive OCR tasks without blocking the user interface.
-   **Diacritics-Agnostic Search**: Intelligent search that ignores Arabic diacritical marks (Tashkeel) for a more user-friendly experience.
-   **Scalable Cloud Infrastructure**: All infrastructure is defined as code using Terraform for repeatable, automated deployments on AWS.
-   **Framework for OCR Fine-Tuning**: Includes scripts to fine-tune the Tesseract OCR engine on custom datasets to achieve higher accuracy on specific fonts.

## Architecture & Tech Stack

This project is built on a containerized microservice architecture, ensuring separation of concerns and scalability.

`[Frontend] <=> [Backend API] <=> [Databases & Message Queue] <=> [OCR Processor]`

| Component             | Technology / Service                                      | Purpose                                                    |
| --------------------- | --------------------------------------------------------- | ---------------------------------------------------------- |
| **Frontend**          | [Next.js](https://nextjs.org/), [React](https://reactjs.org/), [Tailwind CSS](https://tailwindcss.com/) | Provides the user interface for file upload and search.    |
| **Backend API**       | [FastAPI](https://fastapi.tiangolo.com/), [Python](https://www.python.org/)          | Manages users, authentication, and orchestrates services.  |
| **OCR Processor**     | [Tesseract OCR](https://github.com/tesseract-ocr/tesseract), [Python](https://www.python.org/)  | Extracts text from PDF images.                             |
| **User & Metadata DB**| [PostgreSQL](https://www.postgresql.org/)                   | Stores user data and document metadata.                    |
| **Search Index**      | [Elasticsearch](https://www.elastic.co/)                  | Powers the fast, full-text search capabilities.          |
| **Containerization**  | [Docker](https://www.docker.com/) & [Docker Compose](https://docs.docker.com/compose/)    | Containerizes each service for consistency and isolation.  |
| **Cloud Provider**    | **AWS**                                                   |                                                            |
| ┝ **Storage**         | [S3](https://aws.amazon.com/s3/)                          | For durable storage of uploaded PDF files.                 |
| ┝ **Messaging**       | [SQS](https://aws.amazon.com/sqs/)                        | Decouples the API from the OCR processor.                  |
| ┝ **Serverless**      | [Lambda](https://aws.amazon.com/lambda/)                  | Triggers the OCR process upon S3 upload (in production).   |
| ┝ **Infrastructure**  | [Terraform](https://www.terraform.io/)                    | Defines all cloud resources as code (IaC).                 |

## Getting Started: Local Development

### Prerequisites

-   [Docker](https://www.docker.com/get-started) and [Docker Compose](https://docs.docker.com/compose/install/)
-   An AWS account with credentials configured locally (for the backend and OCR worker to connect to SQS/S3).

### Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/your-username/ibhath-arabic-search.git
    cd ibhath-arabic-search
    ```

2.  **Configure Environment Variables:**
    Create a local environment file by copying the example.
    ```bash
    cp .env.example .env
    ```
    Now, open the `.env` file and fill in your AWS credentials and a placeholder name for your S3 bucket and SQS queue.

3.  **Build and Run the Services:**
    From the root of the project, run Docker Compose.
    ```bash
    docker-compose up --build
    ```
    This command will build the images for all services and start them. The `-d` flag can be added to run them in the background.

4.  **Access the Application:**
    -   **Frontend**: [http://localhost:3000](http://localhost:3000)
    -   **Backend API Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
    -   **PostgreSQL Database**: Port `5432`
    -   **Elasticsearch API**: Port `9200`

## AWS Deployment

The infrastructure for this project is fully defined in the `/infrastructure` directory using Terraform.

The deployment process involves:
1.  **Building and Pushing Docker Images**: Each service's Docker image is built and pushed to a private AWS ECR repository.
2.  **Provisioning Infrastructure**: Running `terraform apply` within the `/infrastructure` directory will provision all the necessary AWS resources (S3, SQS, ECR, IAM Roles, etc.).
3.  **Deploying Containers**: The containerized services would then be deployed to a container orchestrator like AWS ECS or EKS, configured to use the provisioned resources.

## License

This project is distributed under the MIT License. See `LICENSE` for more information.
