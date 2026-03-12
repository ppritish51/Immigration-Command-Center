FOIA Request and Status API
Select a Version

1.2.0 documentation - Current
This API allows consumers to create a Freedom of Information Act (FOIA) or Privacy Act (PA) request, for Alien File material, about or on behalf of the subject of record by sending a JSON payload with the required data. Once the payload is validated and successfully ingested, a Request Number will be returned as evidence that the request was successfully submitted. When USCIS has created the case, a Control Number will be returned to track the status of the FOIA/PA Alien File Request.

Sandbox API URL
https://api-int.uscis.gov/first-case-sbox

Authentication
The authentication model uses OAuth 2.0. Client Credentials are granted when you register your Developer App. Using your Client Credentials, you can request for an Access Token by hitting our Authentication URL. Access token are passed in your API's request headers and are validated upon making a request to the API Endpoint.

For more about USCIS Authentication Methods and OAuth 2.0 please see more here.
Sandbox Access Token URL
https://api-int.uscis.gov/oauth/accesstoken

Requirements for FOIA/PA Request API
The following elements are required text for all third-party software applications that subscribe to USCIS' FOIA API. Each requirement has instructions for the third-party software developers. Each requirement will contain a collapsible menu with required text that should appear on the third-party's applications.

#1. General Message Explaining How to Make FOIA/PA Requests to USCIS
Software developers must include the following message in a prominent location in their user interface for creating, submitting, and managing USCIS FOIA/PA requests. The message should be at the beginning of the experience, so users are less likely to make incorrect requests.

Expand to see required text
#2. Message to Explain What Sort of Email Address to Use
Software developers must ensure the following text appears near the form field in which the requester is asked to enter their email address.

When a requester attempts to submit a FOIA/PA request, USCIS' software will look for a USCIS online account matching the email submitted. If none is found, the API will return an error message to the software vendor explaining that request requires a USCIS online account and offering a link to create an account for the vendor to pass to the requester.

Later, when USCIS has finished processing of the request, the requester will receive a message to check their USCIS online account. The requester will be able to download their records there.

Expand to see required text
#3. Message Explaining Which Documents are Required
Software developers must ensure the following text appears near sections that enable the requester to upload or attach documents.

Expand to see required text
#4. Statuses
Should a software developer's app include the FOIA Request Status API, they must ensure the following text appears in a status field and an action field. This will ensure the requester understands what is happening with their request and what they should do next. Based on status, third-party software developers can choose to check the FOIA case status API as often as daily to see if the status of their case has changed.

Expand to see required text
Production Access
Before requesting production access to FOIA Request & Status API, you should:
Have a registered Developer Account for developer.uscis.gov
Have a registered for FOIA Request and Status API - Sandbox
Have actively implemented and tested your API solution for Sandbox.
Minimum of 5 consecutive calendar days of API traffic
Success and Error Responses; 200 and 4xx HTTPS responses tested
Have successfully included the required text in your application (listed above)
If you have met these requirements, please contact USCIS Torch API Developer Support by emailing developersupport@uscis.dhs.gov.
