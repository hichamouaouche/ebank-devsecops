package hiou.hicham.customerservice.dto;

import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

/** Champs modifiables d'un client : ni l'identifiant ni le compte Keycloak ne viennent de la requête. */
public record CustomerRequest(@NotBlank @Size(max = 120) String name,
                              @NotBlank @Email @Size(max = 160) String email) {
}
