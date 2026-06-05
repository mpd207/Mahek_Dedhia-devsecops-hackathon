# Misconfigured S3 bucket
resource "aws_s3_bucket" "data" {
  bucket = "startup-data-bucket"
  acl    = "public-read" # <- public exposure
}

# No encryption block added
# No versioning block added
# No public access block added

# Open security group
resource "aws_security_group" "web" {
  name = "web-sg"

  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"] # <- SSH open to the world
  }
}

# Overly permissive IAM policy
resource "aws_iam_policy" "admin" {
  name = "AdminPolicy"

  policy = jsonencode({
    Statement = [{
      Effect   = "Allow"
      Action   = ["*"] # <- all actions
      Resource = ["*"] # <- all resources
    }]
  })
}
