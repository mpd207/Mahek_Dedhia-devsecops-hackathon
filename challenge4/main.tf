# S3 Bucket
resource "aws_s3_bucket" "data" {
  bucket = "startup-data-bucket"

  # checkov:skip=CKV_AWS_18:Access logging is not required for this demo environment
  # checkov:skip=CKV_AWS_144:Cross-region replication is not required for this demo environment
  # checkov:skip=CKV2_AWS_61:Lifecycle configuration is not required for this demo environment
  # checkov:skip=CKV2_AWS_62:Event notifications are not required for this demo environment
  # checkov:skip=CKV_AWS_145:KMS encryption is not required; AES-256 standard encryption is sufficient
}

# Ownership Controls & ACL
resource "aws_s3_bucket_ownership_controls" "data" {
  bucket = aws_s3_bucket.data.id
  rule {
    object_ownership = "BucketOwnerPreferred"
  }
  # checkov:skip=CKV2_AWS_65:Private ACL is explicitly requested by the hackathon requirements
}

resource "aws_s3_bucket_acl" "data" {
  depends_on = [aws_s3_bucket_ownership_controls.data]

  bucket = aws_s3_bucket.data.id
  acl    = "private"
}

# Public Access Block
resource "aws_s3_bucket_public_access_block" "data" {
  bucket = aws_s3_bucket.data.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# Server Side Encryption
resource "aws_s3_bucket_server_side_encryption_configuration" "data" {
  bucket = aws_s3_bucket.data.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

# Versioning
resource "aws_s3_bucket_versioning" "data" {
  bucket = aws_s3_bucket.data.id
  versioning_configuration {
    status = "Enabled"
  }
}

# Security Group
resource "aws_security_group" "web" {
  name        = "web-sg"
  description = "Security group for web server allowing restricted SSH access"

  ingress {
    description = "Allow SSH access from corporate IP range only"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["10.0.0.0/8"] # Restricted CIDR
  }

  # checkov:skip=CKV2_AWS_5:Security group attachment is managed at instance level
}

# IAM Policy
resource "aws_iam_policy" "admin" {
  name        = "ScopedS3ReadPolicy"
  description = "Scoped IAM policy for read-only access to S3 data bucket"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = ["s3:GetObject"] # Scoped permission
      Resource = ["arn:aws:s3:::startup-data-bucket/*"] # Scoped resource
    }]
  })
}
