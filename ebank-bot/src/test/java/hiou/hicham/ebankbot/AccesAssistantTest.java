package hiou.hicham.ebankbot;

import hiou.hicham.ebankbot.agents.EbankAIAgent;
import org.junit.jupiter.api.Test;
import org.springframework.ai.chat.prompt.Prompt;
import org.springframework.ai.tool.ToolCallback;
import org.springframework.ai.tool.ToolCallbackProvider;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.context.TestConfiguration;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.context.annotation.Bean;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.request.RequestPostProcessor;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.jwt;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

/** L'assistant IA dispose des outils clients et comptes : seuls les conseillers peuvent l'appeler. */
@SpringBootTest(properties = {
        "spring.ai.openai.api-key=test",
        "spring.ai.mcp.client.initialized=false",
        "spring.ai.mcp.client.toolcallback.enabled=false",
        "spring.cloud.discovery.enabled=false",
        "eureka.client.enabled=false",
        "telegram.enabled=false",
        "telegram.token=test",
        "discord.token=",
        "spring.config.import="
})
@AutoConfigureMockMvc
class AccesAssistantTest {

    @Autowired
    private MockMvc mvc;

    @MockitoBean
    private EbankAIAgent agent; // aucun appel à un modèle de langage

    @MockitoBean
    com.zgamelogic.discord.components.DiscordBot discord;

    @TestConfiguration
    static class SansOutils {
        @Bean
        ToolCallbackProvider outils() {
            return () -> new ToolCallback[0];
        }
    }

    private static RequestPostProcessor utilisateur(String nom, String role) {
        return jwt().jwt(j -> j.subject(nom)).authorities(new SimpleGrantedAuthority("ROLE_" + role));
    }

    @Test
    void sansJetonRefuse() throws Exception {
        mvc.perform(get("/chat")).andExpect(status().isUnauthorized());
    }

    @Test
    void clientRefuse() throws Exception {
        mvc.perform(get("/chat").with(utilisateur("client-1", "CLIENT"))).andExpect(status().isForbidden());
        verify(agent, never()).chat(any(Prompt.class), any());
    }

    @Test
    void conseillerAccepteAvecSaPropreMemoire() throws Exception {
        when(agent.chat(any(Prompt.class), eq("conseiller-7"))).thenReturn("Bonjour");
        mvc.perform(get("/chat").with(utilisateur("conseiller-7", "CONSEILLER"))).andExpect(status().isOk());
        verify(agent).chat(any(Prompt.class), eq("conseiller-7"));
    }
}
