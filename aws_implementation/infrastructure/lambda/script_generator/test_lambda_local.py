import os
import sys
import unittest
from unittest.mock import MagicMock, patch

# Add src to path for import - Corrected path
sys.path.append(os.path.join(os.path.dirname(__file__), '../../../src'))

# Mock environment variables
os.environ['S3_BUCKET_NAME'] = 'test-bucket'
os.environ['DYNAMODB_TABLE_NAME'] = 'test-table'
os.environ['OPENAI_API_KEY'] = 'test-key'

# Mock openai module before importing script_factory
sys.modules['openai'] = MagicMock()


# Mock boto3 before importing lambda_function
with patch('boto3.client'), patch('boto3.resource'):
    import lambda_function

class TestLambdaFunction(unittest.TestCase):
    @patch('lambda_function.DynamicScriptGenerator')
    @patch('lambda_function.s3')
    @patch('lambda_function.dynamodb')
    def test_single_generation(self, mock_dynamodb, mock_s3, MockGenerator):
        # Setup mock generator
        mock_gen_instance = MockGenerator.return_value
        mock_gen_instance.get_all_animals.return_value = ['koala']
        mock_gen_instance.generate_script.return_value = "Test Script Content"
        
        # Setup mock DynamoDB table
        mock_table = MagicMock()
        mock_dynamodb.Table.return_value = mock_table
        
        # Invoke lambda
        event = {'action': 'single'}
        context = {}
        response = lambda_function.lambda_handler(event, context)
        
        # Verify response
        self.assertEqual(response['statusCode'], 200)
        
        # Verify S3 upload
        mock_s3.put_object.assert_called_once()
        call_args = mock_s3.put_object.call_args[1]
        self.assertEqual(call_args['Bucket'], 'test-bucket')
        self.assertIn('scripts/script_', call_args['Key'])
        
        # Verify DynamoDB write
        mock_table.put_item.assert_called_once()
        
    @patch('lambda_function.DynamicScriptGenerator')
    @patch('lambda_function.s3')
    @patch('lambda_function.dynamodb')
    def test_batch_generation(self, mock_dynamodb, mock_s3, MockGenerator):
        # Setup mock generator
        mock_gen_instance = MockGenerator.return_value
        mock_gen_instance.get_all_animals.return_value = ['koala', 'wombat']
        mock_gen_instance.generate_script.return_value = "Test Script Content"
        
        # Setup mock DynamoDB table
        mock_table = MagicMock()
        mock_dynamodb.Table.return_value = mock_table
        
        # Invoke lambda
        event = {'action': 'generate_all'}
        context = {}
        response = lambda_function.lambda_handler(event, context)
        
        # Verify response
        self.assertEqual(response['statusCode'], 200)
        
        # Verify S3 upload (called twice)
        self.assertEqual(mock_s3.put_object.call_count, 2)
        
        # Verify DynamoDB write (called twice)
        self.assertEqual(mock_table.put_item.call_count, 2)

if __name__ == '__main__':
    unittest.main()
