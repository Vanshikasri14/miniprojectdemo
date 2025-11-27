output "resource_group_name" {
  description = "Resource group name"
  value       = azurerm_resource_group.automl.name
}

output "acr_login_server" {
  description = "ACR login server"
  value       = azurerm_container_registry.automl.login_server
}

output "postgres_fqdn" {
  description = "PostgreSQL FQDN"
  value       = azurerm_postgresql_flexible_server.automl.fqdn
}

output "redis_hostname" {
  description = "Redis hostname"
  value       = azurerm_redis_cache.automl.hostname
}

output "redis_primary_key" {
  description = "Redis primary key"
  value       = azurerm_redis_cache.automl.primary_access_key
  sensitive   = true
}

output "storage_account_name" {
  description = "Storage account name"
  value       = azurerm_storage_account.automl.name
}

output "storage_primary_key" {
  description = "Storage primary key"
  value       = azurerm_storage_account.automl.primary_access_key
  sensitive   = true
}

output "aks_cluster_name" {
  description = "AKS cluster name"
  value       = azurerm_kubernetes_cluster.automl.name
}

output "app_insights_instrumentation_key" {
  description = "Application Insights instrumentation key"
  value       = azurerm_application_insights.automl.instrumentation_key
  sensitive   = true
}
