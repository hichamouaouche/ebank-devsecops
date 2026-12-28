package hiou.hicham.customerservice;

import hiou.hicham.customerservice.entities.Customer;
import hiou.hicham.customerservice.repository.CustomerRepository;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.request.RequestPostProcessor;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.jwt;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.delete;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.put;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

/** Modification et suppression d'un client : droits d'accès, validation et effet en base. */
@SpringBootTest(properties = {
        "spring.datasource.url=jdbc:h2:mem:crud;DB_CLOSE_DELAY=-1",
        "spring.datasource.username=sa",
        "spring.datasource.password=",
        "spring.cloud.discovery.enabled=false",
        "eureka.client.enabled=false",
        "spring.kafka.listener.auto-startup=false"
})
@AutoConfigureMockMvc
class CustomerCrudSecurityTest {

    private static final String CORPS = "{\"name\":\"Nouveau Nom\",\"email\":\"nouveau@example.org\"}";

    @Autowired
    private MockMvc mvc;
    @Autowired
    private CustomerRepository repository;

    private Long id;

    @BeforeEach
    void preparer() {
        id = repository.save(Customer.builder().name("Client Test").email("client@example.org").build()).getId();
    }

    private static RequestPostProcessor role(String nom) {
        return jwt().authorities(new SimpleGrantedAuthority("ROLE_" + nom));
    }

    @Test
    void modificationRefuseeSansJeton() throws Exception {
        mvc.perform(put("/customers/{id}", id).contentType(MediaType.APPLICATION_JSON).content(CORPS))
                .andExpect(status().isUnauthorized());
    }

    @Test
    void suppressionRefuseeAUnClient() throws Exception {
        mvc.perform(delete("/customers/{id}", id).with(role("CLIENT"))).andExpect(status().isForbidden());
        assertTrue(repository.existsById(id));
    }

    @Test
    void modificationParUnConseiller() throws Exception {
        mvc.perform(put("/customers/{id}", id).with(role("CONSEILLER"))
                        .contentType(MediaType.APPLICATION_JSON).content(CORPS))
                .andExpect(status().isOk());
        assertEquals("Nouveau Nom", repository.findById(id).orElseThrow().getName());
    }

    @Test
    void adresseInvalideRefusee() throws Exception {
        mvc.perform(put("/customers/{id}", id).with(role("CONSEILLER"))
                        .contentType(MediaType.APPLICATION_JSON).content("{\"name\":\"X\",\"email\":\"pas-une-adresse\"}"))
                .andExpect(status().isBadRequest());
    }

    @Test
    void suppressionParUnConseiller() throws Exception {
        mvc.perform(delete("/customers/{id}", id).with(role("CONSEILLER"))).andExpect(status().isNoContent());
        assertFalse(repository.existsById(id));
    }

    @Test
    void lectureDunClientInconnu() throws Exception {
        mvc.perform(get("/customers/{id}", 999999).with(role("CONSEILLER"))).andExpect(status().isNotFound());
    }

    @Test
    void clientInconnu() throws Exception {
        mvc.perform(delete("/customers/{id}", 999999).with(role("ADMIN"))).andExpect(status().isNotFound());
    }
}
