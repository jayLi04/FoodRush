import 'package:http/http.dart' as http;

class ApiService {
  // UPDATE THIS WITH YOUR BACKEND URL
  static const String baseUrl = 'http://192.168.1.100:8000/api';
  static Future<Map<String, dynamic>> register(
    String email,
    String password,
    String name,
    String role,
    String? phone,
  ) async {
    final response = await http.post(
      Uri.parse('$baseUrl/auth/register'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'email': email,
        'password': password,
        'name': name,
        'role': role,
        'phone': phone,
      }),
    );
    return jsonDecode(response.body);
  }

  static Future<Map<String, dynamic>> login(
    String email,
    String password,
  ) async {
    final response = await http.post(
      Uri.parse('$baseUrl/auth/login'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'email': email, 'password': password}),
    );
    return jsonDecode(response.body);
  }

  static Future<Map<String, dynamic>> getVendors(String token) async {
    final response = await http.get(
      Uri.parse('$baseUrl/customer/vendors'),
      headers: {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer $token',
      },
    );
    return jsonDecode(response.body);
  }

  static Future<Map<String, dynamic>> getVendorMenu(
    int vendorId,
    String token,
  ) async {
    final response = await http.get(
      Uri.parse('$baseUrl/customer/vendor/$vendorId/menu'),
      headers: {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer $token',
      },
    );
    return jsonDecode(response.body);
  }

  static Future<Map<String, dynamic>> createOrder(
    Map<String, dynamic> orderData,
    String token,
  ) async {
    final response = await http.post(
      Uri.parse('$baseUrl/customer/orders'),
      headers: {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer $token',
      },
      body: jsonEncode(orderData),
    );
    return jsonDecode(response.body);
  }

  static Future<Map<String, dynamic>> getCustomerOrders(String token) async {
    final response = await http.get(
      Uri.parse('$baseUrl/customer/orders'),
      headers: {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer $token',
      },
    );
    return jsonDecode(response.body);
  }

  static Future<Map<String, dynamic>> getVendorOrders(String token) async {
    final response = await http.get(
      Uri.parse('$baseUrl/vendor/orders'),
      headers: {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer $token',
      },
    );
    return jsonDecode(response.body);
  }

  static Future<Map<String, dynamic>> getVendorMenu(String token) async {
    final response = await http.get(
      Uri.parse('$baseUrl/vendor/menu'),
      headers: {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer $token',
      },
    );
    return jsonDecode(response.body);
  }

  static Future<Map<String, dynamic>> addMenuItem(
    Map<String, dynamic> itemData,
    String token,
  ) async {
    final response = await http.post(
      Uri.parse('$baseUrl/vendor/menu'),
      headers: {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer $token',
      },
      body: jsonEncode(itemData),
    );
    return jsonDecode(response.body);
  }
}
