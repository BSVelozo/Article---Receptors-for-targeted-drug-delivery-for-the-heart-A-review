library(gganatogram)
library(dplyr)
library(tidyr)
library(ggplot2)
library(patchwork)  # Para colocar os gráficos lado a lado

# 1. Carregar e calcular a média dos dados
df <- read.delim("PECAM1_processed.tsv", stringsAsFactors = FALSE)
colnames(df)[1] <- "study"

df_media <- df %>%
  summarise(across(-study, ~ mean(.x, na.rm = TRUE))) %>%
  pivot_longer(cols = everything(), names_to = "organ", values_to = "value")

# 2. Padronizar os nomes dos órgãos
df_media <- df_media %>%
  mutate(organ = case_when(
    organ == "adrenal"         ~ "adrenal_gland",
    organ == "lymph.node"      ~ "lymph_node",
    organ == "skeletal.muscle" ~ "skeletal_muscle",
    organ == "sigmoid.colon"   ~ "colon",
    organ == "fallopian.tube"  ~ "fallopian_tube",
    organ == "subcutaneous.adipose.tissue" ~ "adipose_tissue",
    organ == "adipose"         ~ "adipose_tissue",
    organ == "thyroid"         ~ "thyroid_gland",
    organ == "endometrium"     ~ "uterus", # O gganatogram usa 'uterus' para toda a estrutura
    TRUE ~ organ
  )) %>%
  group_by(organ) %>%
  summarise(value = mean(value, na.rm = TRUE)) %>%
  ungroup()

# Pegar o valor máximo para a escala de cores ficar igual nos dois corpos
valor_maximo <- max(df_media$value, na.rm = TRUE)

# 3. Preparar dados MASCULINOS (Filtra apenas órgãos que o homem tem)
plot_data_male <- hgMale_key %>% 
  select(-value) %>%                  
  inner_join(df_media, by = "organ") 

# 4. Preparar dados FEMININOS (Filtra apenas órgãos que a mulher tem)
plot_data_female <- hgFemale_key %>% 
  select(-value) %>%                  
  inner_join(df_media, by = "organ") 

# 5. Criar o gráfico MASCULINO
p_male <- gganatogram(data = plot_data_male, 
                      fillOutline = '#f0f0f0', organism = 'human', sex = 'male', fill = "value") + 
  theme_void() + 
  scale_fill_gradient(low = "#fff5f0", high = "#cb181d", limits = c(0, valor_maximo)) + 
  labs(title = "Male") +                       # Título em inglês
  theme(plot.title = element_text(hjust = 0.5, face = "bold"),
        legend.position = "none")               # Esconde a legenda deste (vamos usar a do feminino)

# 6. Criar o gráfico FEMININO
p_female <- gganatogram(data = plot_data_female, 
                        fillOutline = '#f0f0f0', organism = 'human', sex = 'female', fill = "value") + 
  theme_void() + 
  scale_fill_gradient(low = "#fff5f0", high = "#cb181d", 
                      limits = c(0, valor_maximo), 
                      name = "Mean expression\n(TPM)") +   # Legenda em inglês com indicação de TPM
  labs(title = "Female") +                     # Título em inglês
  theme(plot.title = element_text(hjust = 0.5, face = "bold"))

# 7. Juntar os dois gráficos lado a lado sem título geral (apenas fundo branco)
grafico_final <- p_male + p_female + 
  plot_annotation(theme = theme(plot.background = element_rect(fill = "white", color = NA)))

# Exibir o gráfico
print(grafico_final)

# Salvar com uma boa largura para caber os dois
ggsave("Expressao_PECAM1_Ambos_Sexos.png", plot = grafico_final, width = 10, height = 8, dpi = 300)