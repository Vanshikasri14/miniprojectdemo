variable "resource_group_name" {
  description = "Name of the resource group"
  type        = string
  default     = "automl-rg"
}

variable "location" {
  description = "Azure region"
  type        = string
  default     = "eastus"
}

variable "acr_name" {
  description = "Azure Container Registry name"
  type        = string
  default     = "automlacr"
}

variable "postgres_server_name" {
  description = "PostgreSQL server name"
  type        = string
  default     = "automl-postgres"
}

variable "postgres_admin_username" {
  description = "PostgreSQL admin username"
  type        = string
  default     = "automl_admin"
}

variable "postgres_admin_password" {
  description = "PostgreSQL admin password"
  type        = string
  sensitive   = true
}

variable "postgres_database_name" {
  description = "PostgreSQL database name"
  type        = string
  default     = "automl"
}

variable "redis_name" {
  description = "Redis cache name"
  type        = string
  default     = "automl-redis"
}

variable "storage_account_name" {
  description = "Storage account name"
  type        = string
  default     = "automlartstorage"
}

variable "key_vault_name" {
  description = "Key Vault name"
  type        = string
  default     = "automl-keyvault"
}

variable "aks_cluster_name" {
  description = "AKS cluster name"
  type        = string
  default     = "automl-aks"
}

variable "aks_node_count" {
  description = "Number of AKS nodes"
  type        = number
  default     = 3
}

variable "app_insights_name" {
  description = "Application Insights name"
  type        = string
  default     = "automl-insights"
}

variable "tags" {
  description = "Tags to apply to resources"
  type        = map(string)
  default = {
    Environment = "Production"
    Project     = "AutoML"
    ManagedBy   = "Terraform"
  }
}
