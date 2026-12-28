package hiou.hicham.customerservice.service;

import hiou.hicham.customerservice.entities.Customer;
import hiou.hicham.customerservice.repository.CustomerRepository;
import org.springframework.ai.mcp.annotation.McpTool;

import org.springframework.ai.mcp.annotation.McpToolParam;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.web.server.ResponseStatusException;

import java.util.List;

@Service
public class CustomerService {
    private CustomerRepository customerRepository;

    public CustomerService(CustomerRepository customerRepository) {
        this.customerRepository = customerRepository;
    }
    @McpTool(description = "Get all customers")
    public List<Customer> getAllCustomers() {
        return customerRepository.findAll();
    }

    @McpTool(description = "Get customer by id")
    public Customer findCustomerById(@McpToolParam(description = "The Customer id") Long id){
        return customerRepository.findById(id).orElseThrow(() ->new RuntimeException("Customer not found"));
    }
    @McpTool(description = "Save a new customer. The id is generated automatically.")
    public Customer saveCustomer(@McpToolParam(description = "The customer name") String name,
                                 @McpToolParam(description = "The customer email") String email){
        Customer customer = Customer.builder().name(name).email(email).build();
        return customerRepository.save(customer);
    }

    // Volontairement non exposées comme outils MCP : l'assistant IA ne modifie ni ne supprime de client.
    public Customer updateCustomer(Long id, String name, String email) {
        Customer customer = existant(id);
        customer.setName(name);
        customer.setEmail(email);
        return customerRepository.save(customer);
    }

    public void deleteCustomer(Long id) {
        customerRepository.delete(existant(id));
    }

    private Customer existant(Long id) {
        return customerRepository.findById(id)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Client introuvable"));
    }
}
