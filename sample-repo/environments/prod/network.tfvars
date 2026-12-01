environment          = "prod"
vpc_cidr             = "10.30.0.0/16"
private_subnet_cidrs = ["10.30.1.0/24", "10.30.2.0/24", "10.30.3.0/24"]
enable_nat_gateway   = true
single_nat_gateway   = false
