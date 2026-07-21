"""Azure infrastructure for the PHP publications application (LAMP on containers).

Architecture:
  - Azure Container Registry  → stores the PHP-Apache Docker image
  - Azure Database for MySQL Flexible Server  → managed MySQL 8.0 database
  - Azure App Service Plan (Linux, B1)  → compute for the web app
  - Azure Web App  → runs the container image pulled from ACR

Required config:
  pulumi config set php-publications:db_admin_password <password> --secret

Optional config:
  pulumi config set azure-native:location <region>         (default: eastus)
  pulumi config set php-publications:db_admin_login <user> (default: mysqladmin)
  pulumi config set php-publications:image_tag <tag>       (default: latest)
"""

import pulumi
from pulumi_azure_native import containerregistry, dbformysql, resources, web

# ── Configuration ─────────────────────────────────────────────────────────────
cfg = pulumi.Config()
azure_cfg = pulumi.Config("azure-native")

location = azure_cfg.get("location") or "eastus"
db_admin_login: str = cfg.get("db_admin_login") or "mysqladmin"
db_admin_password = cfg.require_secret("db_admin_password")
image_tag: str = cfg.get("image_tag") or "latest"

# ── Resource Group ────────────────────────────────────────────────────────────
resource_group = resources.ResourceGroup(
    "php-publications-rg",
    location=location,
)

# ── Azure Container Registry ──────────────────────────────────────────────────
# Basic SKU is sufficient for a dev/small-scale deployment.
acr = containerregistry.Registry(
    "phpacr",
    resource_group_name=resource_group.name,
    location=resource_group.location,
    sku=containerregistry.SkuArgs(name=containerregistry.SkuName.BASIC),
    admin_user_enabled=True,
)

# Retrieve ACR admin credentials so App Service can pull private images.
acr_credentials = containerregistry.list_registry_credentials_output(
    resource_group_name=resource_group.name,
    registry_name=acr.name,
)
acr_username = acr_credentials.username
acr_password = acr_credentials.passwords[0].value  # type: ignore[index]

# ── MySQL Flexible Server ─────────────────────────────────────────────────────
mysql_server = dbformysql.Server(
    "php-mysql",
    resource_group_name=resource_group.name,
    location=resource_group.location,
    administrator_login=db_admin_login,
    administrator_login_password=db_admin_password,
    sku=dbformysql.MySQLServerSkuArgs(
        name="Standard_B1ms",
        tier=dbformysql.ServerSkuTier.BURSTABLE,
    ),
    storage=dbformysql.StorageArgs(
        storage_size_gb=20,
        auto_grow=dbformysql.EnableStatusEnum.ENABLED,
    ),
    backup=dbformysql.BackupArgs(
        backup_retention_days=7,
        geo_redundant_backup=dbformysql.EnableStatusEnum.DISABLED,
    ),
    version=dbformysql.ServerVersion.SERVER_VERSION_8_0_21,
    create_mode=dbformysql.CreateMode.DEFAULT,
)

# Allow connections from Azure services (0.0.0.0 → 0.0.0.0 is the Azure rule).
mysql_firewall_azure = dbformysql.FirewallRule(
    "allow-azure-services",
    resource_group_name=resource_group.name,
    server_name=mysql_server.name,
    start_ip_address="0.0.0.0",
    end_ip_address="0.0.0.0",
)

# Create the publications database.
mysql_database = dbformysql.Database(
    "publicaciones-db",
    resource_group_name=resource_group.name,
    server_name=mysql_server.name,
    charset="utf8mb4",
    collation="utf8mb4_unicode_ci",
)

# ── App Service Plan (Linux) ──────────────────────────────────────────────────
app_plan = web.AppServicePlan(
    "php-plan",
    resource_group_name=resource_group.name,
    location=resource_group.location,
    kind="Linux",
    reserved=True,  # required for Linux container plans
    sku=web.SkuDescriptionArgs(
        name="B1",
        tier="Basic",
        size="B1",
        family="B",
        capacity=1,
    ),
)

# ── Web App (Linux container) ─────────────────────────────────────────────────
# The image is pulled from ACR; build and push it before running `pulumi up`:
#   docker build -t <acr_login_server>/php-publications:<tag> ./app
#   docker push <acr_login_server>/php-publications:<tag>
image_url = pulumi.Output.all(acr.login_server, image_tag).apply(
    lambda args: f"DOCKER|{args[0]}/php-publications:{args[1]}"
)

web_app = web.WebApp(
    "php-publications-app",
    resource_group_name=resource_group.name,
    location=resource_group.location,
    server_farm_id=app_plan.id,
    kind="app,linux",
    https_only=True,
    site_config=web.SiteConfigArgs(
        linux_fx_version=image_url,
        always_on=True,
        app_settings=[
            # ACR credentials so App Service can pull the private image.
            web.NameValuePairArgs(
                name="DOCKER_REGISTRY_SERVER_URL",
                value=acr.login_server.apply(lambda s: f"https://{s}"),
            ),
            web.NameValuePairArgs(
                name="DOCKER_REGISTRY_SERVER_USERNAME",
                value=acr_username,
            ),
            web.NameValuePairArgs(
                name="DOCKER_REGISTRY_SERVER_PASSWORD",
                value=acr_password,
            ),
            # Database connection variables consumed by app/config.php.
            web.NameValuePairArgs(
                name="DB_HOST",
                value=mysql_server.fully_qualified_domain_name,
            ),
            web.NameValuePairArgs(name="DB_NAME", value="publicaciones"),
            web.NameValuePairArgs(name="DB_USER", value=db_admin_login),
            web.NameValuePairArgs(name="DB_PASS", value=db_admin_password),
            web.NameValuePairArgs(name="DB_PORT", value="3306"),
            # App Service storage not needed for stateless containers.
            web.NameValuePairArgs(
                name="WEBSITES_ENABLE_APP_SERVICE_STORAGE", value="false"
            ),
            # PHP-Apache listens on port 80.
            web.NameValuePairArgs(name="WEBSITES_PORT", value="80"),
        ],
    ),
    opts=pulumi.ResourceOptions(
        depends_on=[mysql_firewall_azure, mysql_database],
    ),
)

# ── Stack Outputs ─────────────────────────────────────────────────────────────
pulumi.export(
    "app_url",
    web_app.default_host_name.apply(lambda h: f"https://{h}"),
)
pulumi.export("acr_login_server", acr.login_server)
pulumi.export("mysql_host", mysql_server.fully_qualified_domain_name)
