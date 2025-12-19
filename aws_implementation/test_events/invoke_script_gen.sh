
#!/bin/bash
    
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
aws lambda invoke --function-name instagram-reel-script-generator --region us-east-1 --payload file://"${SCRIPT_DIR}/script_event.json" --cli-binary-format raw-in-base64-out response.json