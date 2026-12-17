\# Tea Time Smart System



A full-stack, real-time order management system designed to streamline tea shop operations, manage customer queues, and simplify order tracking.



\## Project Overview



Tea Time Smart System addresses real-world order management challenges in a tea shop handling approximately 100–150 orders daily.



The application connects customers, counter staff, kitchen staff, and business owners through a centralized digital platform.



\## Key Features



\- Customer-friendly digital ordering interface

\- Counter dashboard for order management

\- Kitchen dashboard for order preparation

\- Real-time order status updates using Socket.IO

\- QR-code-based order tracking

\- Digital order token display

\- Owner dashboard for business management

\- Database-driven order management

\- REST API integration



\## Technology Stack



| Category | Technologies |

|---|---|

| Programming | Python, JavaScript |

| Backend | Flask |

| Frontend | HTML, CSS, JavaScript, Jinja2 |

| Database ORM | SQLAlchemy |

| Real-Time Communication | Flask-SocketIO |

| QR Code Generation | QRCode |

| Version Control | Git and GitHub |



\## System Architecture



Customer Interface

&#x20;       |

&#x20;       v

Flask Backend / REST APIs

&#x20;       |

&#x20;       +-- SQLAlchemy Database

&#x20;       |

&#x20;       +-- Counter Dashboard

&#x20;       |

&#x20;       +-- Kitchen Dashboard

&#x20;       |

&#x20;       +-- Owner Dashboard

&#x20;       |

&#x20;       +-- Real-Time Order Display



\## Order Workflow



1\. Customer places an order.

2\. The order is registered in the system.

3\. Kitchen staff receive the order.

4\. Order status changes from Pending to Preparing.

5\. Once completed, the status changes to Ready.

6\. Customers can track their orders digitally.



\## Project Structure



&#x20;   tea-time-smart-system/

&#x20;   |-- app.py

&#x20;   |-- owner.py

&#x20;   |-- requirements.txt

&#x20;   |-- .gitignore

&#x20;   |-- README.md

&#x20;   |-- static/

&#x20;   |   |-- css/

&#x20;   |   |   |-- style.css

&#x20;   |   |-- js/

&#x20;   |       |-- script.js

&#x20;   |-- templates/

&#x20;       |-- admin.html

&#x20;       |-- cart.html

&#x20;       |-- counter.html

&#x20;       |-- display.html

&#x20;       |-- index.html

&#x20;       |-- kitchen.html

&#x20;       |-- login.html

&#x20;       |-- owner.html

&#x20;       |-- token.html

&#x20;       |-- tracking.html



\## Installation and Setup



\### 1. Clone the repository



```bash

git clone https://github.com/twinilm/tea-time-smart-system.git

cd tea-time-smart-system

```



\### 2. Create a virtual environment



```bash

python -m venv venv

```



\### 3. Activate the virtual environment



Windows:



```powershell

.\\venv\\Scripts\\Activate.ps1

```



Linux or macOS:



```bash

source venv/bin/activate

```



\### 4. Install dependencies



```bash

pip install -r requirements.txt

```



\### 5. Run the application



```bash

python app.py

```



\### 6. Open the application



Visit http://127.0.0.1:5000



\## Application Interfaces



| Interface | Route |

|---|---|

| Customer | / |

| Counter | /counter |

| Kitchen | /kitchen |

| Order Display | /display |

| Owner | /owner |



\## Software Engineering Concepts



\- Full-stack application development

\- REST API design

\- Relational database management

\- Event-driven communication

\- Client-server architecture

\- Order lifecycle management

\- Real-time data synchronization

\- Version control



\## Future Enhancements



\- Automated unit and integration testing

\- Advanced business analytics

\- Inventory management

\- Cloud deployment

\- Multi-branch support

\- Improved authentication and authorization



\## Author



Twinil Kumar Mudadla



B.Tech Computer Science and Engineering  

SRM University AP



GitHub: https://github.com/twinilm



\## Project Status



Functional prototype under active development.



Developed to explore practical software engineering solutions for real-world business challenges.

