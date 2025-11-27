terraform {
  required_version = ">= 1.0"
  
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.0"
    }
  }
  
  backend "azurerm" {
    resource_group_name  = "terraform-state-rg"
    storage_account_name = "terraformstate"
    container_name       = "tfstate"
    key                  = "automl.terraform.tfstate"
  }
}

provider "azurerm" {
  features {}
}

# Resource Group
resource "azurerm_resource_group" "automl" {
  name     = var.resource_group_name
  location = var.location
  
  tags = var.tags
}

# Azure Container Registry
resource "azurerm_container_registry" "automl" {
  name                = var.acr_name
  resource_group_name = azurerm_resource_group.automl.name
  location            = azurerm_resource_group.automl.location
  sku                 = "Standard"
  admin_enabled       = true
  
  tags = var.tags
}

# PostgreSQL Flexible Server
resource "azurerm_postgresql_flexible_server" "automl" {
  name                   = var.postgres_server_name
  resource_group_name    = azurerm_resource_group.automl.name
  location               = azurerm_resource_group.automl.location
  version                = "15"
  administrator_login    = var.postgres_admin_username
  administrator_password = var.postgres_admin_password
  storage_mb             = 32768
  sku_name               = "GP_Standard_D2s_v3"
  
  tags = var.tags
}

resource "azurerm_postgresql_flexible_server_database" "automl" {
  name      = var.postgres_database_name
  server_id = azurerm_postgresql_flexible_server.automl.id
  charset   = "UTF8"
  collation = "en_US.utf8"
}

# Azure Redis Cache
resource "azurerm_redis_cache" "automl" {
  name                = var.redis_name
  location            = azurerm_resource_group.automl.location
  resource_group_name = azurerm_resource_group.automl.name
  capacity            = 1
  family              = "C"
  sku_name            = "Standard"
  enable_non_ssl_port = false
  minimum_tls_version = "1.2"
  
  redis_configuration {
    maxmemory_policy = "allkeys-lru"
  }
  
  tags = var.tags
}

# Storage Account
resource "azurerm_storage_account" "automl" {
  name                     = var.storage_account_name
  resource_group_name      = azurerm_resource_group.automl.name
  location                 = azurerm_resource_group.automl.location
  account_tier             = "Standard"
  account_replication_type = "LRS"
  
  tags = var.tags
}

resource "azurerm_storage_container" "artifacts" {
  name                  = "artifacts"
  storage_account_name  = azurerm_storage_account.automl.name
  container_access_type = "private"
}

# Key Vault
resource "azurerm_key_vault" "automl" {
  name                = var.key_vault_name
  location            = azurerm_resource_group.automl.location
  resource_group_name = azurerm_resource_group.automl.name
  tenant_id           = data.azurerm_client_config.current.tenant_id
  sku_name            = "standard"
  
  purge_protection_enabled = true
  
  tags = var.tags
}

# AKS Cluster
resource "azurerm_kubernetes_cluster" "automl" {
  name                = var.aks_cluster_name
  location            = azurerm_resource_group.automl.location
  resource_group_name = azurerm_resource_group.automl.name
  dns_prefix          = "automl"
  
  default_node_pool {
    name       = "default"
    node_count = var.aks_node_count
    vm_size    = "Standard_D4s_v3"
  }
  
  identity {
    type = "SystemAssigned"
  }
  
  tags = var.tags
}

# Application Insights
resource "azurerm_application_insights" "automl" {
  name                = var.app_insights_name
  location            = azurerm_resource_group.automl.location
  resource_group_name = azurerm_resource_group.automl.name
  application_type    = "web"
  
  tags = var.tags
}

# Data source
data "azurerm_client_config" "current" {}
