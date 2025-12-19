#!/usr/bin/env python3
"""
Local test script for the script generation Lambda function.
This allows testing the Lambda logic without deploying to AWS.
"""

import json
import sys
import os

# Set mock environment variables for local testing
os.environ['S3_BUCKET_NAME'] = 'mock-bucket'
os.environ['DYNAMODB_TABLE_NAME'] = 'mock-table'

# Add the Lambda function directory to path
sys.path.insert(0, 'infrastructure/lambda/script_generator')

# Import the Lambda function
from lambda_function import generate_script

def test_script_generation(event_file):
    """Test the script generation with a test event"""
    
    # Load test event
    print(f"Loading test event from: {event_file}")
    with open(event_file, 'r') as f:
        event = json.load(f)
    
    print(f"\n{'='*60}")
    print("TEST EVENT")
    print(f"{'='*60}")
    print(json.dumps(event, indent=2))
    
    # Extract template type from event
    template_type = event.get('template_type', None)
    print(f"\n{'='*60}")
    print(f"TESTING SCRIPT GENERATION")
    print(f"Template Type: {template_type}")
    print(f"{'='*60}\n")
    
    # Generate script using the Lambda function's logic
    script_text, used_template_type = generate_script(template_type)
    
    # Display results
    print(f"\n{'='*60}")
    print("GENERATED SCRIPT")
    print(f"{'='*60}")
    print(f"Template Used: {used_template_type}")
    print(f"{'='*60}")
    print(script_text)
    print(f"{'='*60}")
    print(f"Character Count: {len(script_text)}")
    print(f"Word Count: {len(script_text.split())}")
    
    # Estimate duration (same as script_generator.py)
    word_count = len(script_text.split())
    duration = int((word_count / 150) * 60)
    print(f"Estimated Duration: ~{duration} seconds")
    print(f"{'='*60}\n")
    
    # Save the generated script to a file for inspection
    output_file = f"test_output_script_{used_template_type}.txt"
    with open(output_file, 'w') as f:
        f.write(script_text)
    print(f"✅ Script saved to: {output_file}")
    
    return {
        'template_type': used_template_type,
        'script_text': script_text,
        'character_count': len(script_text),
        'word_count': len(script_text.split()),
        'estimated_duration': duration
    }


if __name__ == "__main__":
    # Default to the test event file
    event_file = "test_events/script_event.json"
    
    if len(sys.argv) > 1:
        event_file = sys.argv[1]
    
    if not os.path.exists(event_file):
        print(f"❌ Error: Test event file not found: {event_file}")
        sys.exit(1)
    
    try:
        result = test_script_generation(event_file)
        print("\n✅ Script generation test completed successfully!")
        print(f"\nResult Summary:")
        print(f"  - Template: {result['template_type']}")
        print(f"  - Words: {result['word_count']}")
        print(f"  - Duration: ~{result['estimated_duration']}s")
    except Exception as e:
        print(f"\n❌ Test failed with error:")
        print(f"  {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
