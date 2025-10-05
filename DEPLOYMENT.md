# Guía de Despliegue - Multi-VPC Data Lake

## Estructura del Proyecto

```
multi-vpc-datalake/
├── app.py                          # Punto de entrada (✅ REEMPLAZAR)
├── requirements.txt                # Dependencias (✅ REEMPLAZAR)
├── multi_vpc_datalake/
│   ├── __init__.py                 # Ya existe
│   ├── networking_stack.py         # ✅ CREAR NUEVO
│   └── datalake_stack.py          # ✅ CREAR NUEVO
└── scripts/
    ├── upload_sample_data.py      # ✅ CREAR (siguiente paso)
    └── cleanup.sh                  # ✅ CREAR (siguiente paso)
```

## Paso 1: Preparar los archivos

### 1.1 Reemplazar `app.py`
```bash
cd ~/Documentos/AWS/multi-vpc-datalake
# Copia el contenido del artifact "app.py"
```

### 1.2 Crear los stacks
```bash
# Crear networking_stack.py
nano multi_vpc_datalake/networking_stack.py
# Copia el contenido del artifact "networking_stack.py"

# Crear datalake_stack.py
nano multi_vpc_datalake/datalake_stack.py
# Copia el contenido del artifact "datalake_stack.py"
```

### 1.3 Actualizar requirements.txt
```bash
# Copia el contenido del artifact "requirements.txt"
nano requirements.txt

# Reinstalar dependencias
source .venv/bin/activate
pip install -r requirements.txt
```

## Paso 2: Verificar la síntesis

```bash
# Sintetizar los stacks (NO despliega, solo valida)
cdk synth

# Ver los stacks disponibles
cdk ls
```

Deberías ver:
```
NetworkingStack
DataLakeStack
```

## Paso 3: Revisar cambios antes de desplegar

```bash
# Ver qué recursos se crearán en cada stack
cdk diff NetworkingStack
cdk diff DataLakeStack
```

## Paso 4: Desplegar (¡IMPORTANTE: Esto crea recursos reales!)

### Opción A: Desplegar todo de una vez
```bash
cdk deploy --all
```

### Opción B: Desplegar stack por stack (recomendado)
```bash
# Primero la red
cdk deploy NetworkingStack

# Luego el data lake
cdk deploy DataLakeStack
```

Durante el despliegue:
- Te preguntará si quieres aprobar cambios IAM (escribe `y`)
- El proceso toma 5-10 minutos
- Verás un progreso en tiempo real

## Paso 5: Verificar el despliegue

### En la AWS Console:

**CloudFormation:**
- Ve a: https://console.aws.amazon.com/cloudformation
- Deberías ver 2 stacks: `NetworkingStack` y `DataLakeStack`
- Estado: `CREATE_COMPLETE`

**VPCs:**
- Ve a: https://console.aws.amazon.com/vpc
- Deberías ver 3 VPCs: dev-vpc, staging-vpc, prod-vpc
- Y 1 Transit Gateway

**S3:**
- Ve a: https://s3.console.aws.amazon.com
- Busca el bucket: `datalake-[tu-account-id]-us-east-1`

**Glue:**
- Ve a: https://console.aws.amazon.com/glue
- Databases → Deberías ver: `datalake_db`
- Crawlers → Deberías ver 3 crawlers

### Desde la terminal:

```bash
# Ver outputs de los stacks
aws cloudformation describe-stacks \
  --stack-name NetworkingStack \
  --query 'Stacks[0].Outputs'

aws cloudformation describe-stacks \
  --stack-name DataLakeStack \
  --query 'Stacks[0].Outputs'

# Listar VPCs
aws ec2 describe-vpcs --query 'Vpcs[*].[VpcId,Tags[?Key==`Name`].Value|[0]]'

# Verificar bucket
aws s3 ls | grep datalake
```

## Costos Estimados (us-east-1)

| Recurso | Costo aproximado |
|---------|------------------|
| 3x VPC | Gratis |
| 3x NAT Gateway | ~$0.045/hora × 3 = **$0.135/hora** (~$97/mes) |
| Transit Gateway | ~$0.05/hora = **$0.05/hora** (~$36/mes) |
| TGW Data Transfer | $0.02/GB |
| S3 Standard | $0.023/GB/mes |
| Glue Crawlers | $0.44/DPU-hora (solo cuando se ejecutan) |

**💰 TOTAL ESTIMADO: ~$133/mes si dejas todo corriendo**

### Estrategias para minimizar costos:

1. **Destruir cuando no uses:**
   ```bash
   cdk destroy --all
   ```

2. **Usar solo cuando practiques:**
   - Despliega → practica 2-3 horas → destruye
   - Costo real: ~$0.50 por sesión de práctica

3. **Modificar para desarrollo:**
   - Reducir NAT Gateways a 0 (usar solo subnets públicas para testing)
   - Eliminar Transit Gateway si no lo necesitas ese día

## Próximos Pasos

Una vez desplegado, puedes:

1. **Subir datos al Data Lake** (ver script de ejemplo)
2. **Ejecutar Glue Crawlers** para catalogar datos
3. **Hacer queries con Athena** sobre los datos
4. **Probar conectividad entre VPCs**

## Solución de Problemas

### Error: "Account not bootstrapped"
```bash
cdk bootstrap
```

### Error: "Bucket already exists"
El nombre del bucket debe ser único globalmente. Edita `datalake_stack.py`:
```python
bucket_name=f"datalake-{self.account}-{self.region}-unique123",
```

### Error de permisos
Verifica que tu usuario IAM tenga los permisos necesarios:
```bash
aws sts get-caller-identity
```

### Ver logs de CloudFormation
```bash
# Si algo falla
aws cloudformation describe-stack-events \
  --stack-name NetworkingStack \
  --max-items 10
```

## Limpiar Todo (DESTRUIR RECURSOS)

```bash
# Ver qué se va a destruir
cdk destroy --all --dry-run

# Destruir todo
cdk destroy --all

# Confirmar que se borraron los stacks
aws cloudformation list-stacks \
  --stack-status-filter DELETE_COMPLETE
```

**⚠️ IMPORTANTE:** Siempre destruye los recursos cuando termines de practicar para evitar cargos innecesarios.