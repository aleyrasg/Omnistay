# Infraestructura (Terraform, AWS)

Implementa la arquitectura del profesor (plan de titulación, sección 2). Módulos previstos en `modules/`:

| Módulo | Recursos | Pieza del profesor |
| --- | --- | --- |
| `network` | VPC, subredes públicas y privadas en 2 zonas, NAT, tablas de ruteo | Base |
| `security` | Security Groups capa a capa, AWS WAF (reglas administradas + límite por IP) | Firewall |
| `vpn` | Instancia t4g.nano con WireGuard (bastión) | VPN |
| `edge` | Application Load Balancer, certificado ACM, S3 + CloudFront para la PWA | Balanceador |
| `compute` | Launch template, Auto Scaling Group (mín. 2), ECR | Clúster web |
| `database` | RDS PostgreSQL Multi-AZ + réplica de lectura, ElastiCache Redis | Bases de datos |

`envs/dev` combina los módulos para el entorno de demostración.

```bash
cd infra/terraform/envs/dev
terraform init
terraform plan      # evidencia de cada cambio
terraform apply     # levantar para una demostración
terraform destroy   # apagar y no gastar créditos
```

Antes de empezar: confirmar qué servicios permite la cuenta de AWS Academy (ver `docs/stack-y-monorepo.md`, sección 3.8).
