# XSUAA in Python

> A smaple project to showcase the use of XSUAA in a Python project


## Project Environment set-up

Step1: To create a virtual runtime environment (one time)
`python -m venv venv`

Step2: Activate the Virtual environment
 
 * windows
`.\venv\Scripts\activate`

* non windows
`source venv/bin/activate`


Step3: Install the Requirements
`pip install -r requirements.txt`


## Run the Project
`python app.py`


## Route Guard via XSUAA
Step1: Define the Role template and scope in [xs-security.json](../xs-security.json)

Step2: Check for auth token in the HTTP request and decide if to allow user ahead or not, see `/validate` route in [app.py](../app.py)


## BTP Trial a/c

### Deployment

Login to CF cli
`cf login -a https://api.cf.sap.hana.ondemand.com --sso`

To push the updates (make sure [manifest.yml](../manifest.yml) is avilable)
`cf push`

To trace logs
`cf logs xsuaa-flask-demo`

## References

1.  BTP 
 - IMT Canary Dev: https://api.cf.sap.hana.ondemand.com
 - Org: AIS Cloud Foundry_IMT
 - Sapce: dev

2. Supported Python versions: [3.9.23 3.10.17 3.11.12 3.12.10 3.13.5]
    - Python buildpack version must be supported in BTP, mismatch will cause deployment time error
